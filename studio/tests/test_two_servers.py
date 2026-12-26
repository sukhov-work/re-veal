"""Two real `reveal-studio serve` processes on one tmp tree, each with its own lock file, as a drive runs beside the
owner's server: the one that starts a render finishes it, and the other takes it over once the first is gone."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json

from .conftest import Client, free_port, wait_for, wait_record

SLOW = "render=6"
"""The fake render's length: the second server must be up before it ends (a start took about 1 s on 2026-12-26)."""


class Server:
    def __init__(self, settings: Settings, folder: Path, name: str) -> None:
        self.log = folder / f"{name}.log"
        port = free_port()
        argv = [sys.executable, "-m", "reveal_studio", "serve", "--root", str(settings.root), "--port", str(port)]
        argv += ["--no-browser", "--lock", str(folder / f"{name}.lock"), "--runs-date", settings.runs_date]
        with open(self.log, "ab") as fh:
            self.proc = subprocess.Popen(
                argv, stdout=fh, stderr=subprocess.STDOUT, env={**os.environ, "FAKE_SLOW": SLOW}
            )
        self.client = Client(port)
        wait_for(self.answers, timeout=30)

    def answers(self) -> bool:
        assert self.proc.poll() is None, self.log.read_text()
        try:
            return self.client.get("/api/registry")[0] == 200
        except OSError:
            return False

    def stop(self) -> None:
        self.proc.terminate()
        self.proc.wait(10)


def test_a_render_is_finished_by_its_own_server_and_taken_over_once_that_is_gone(
    settings: Settings, registered: tuple[Path, Json], tmp_path: Path
) -> None:
    """Backlog T88 and T119 at runtime. Before, the second server re-attached the first one's render at its start and
    raced it to the record ("finished after a restart", no exit code). Mutation: `_owned_elsewhere` answering
    False, or the two keys left out of start_stage's record, turns this red."""
    d, j = registered
    servers: list[Server] = []

    def render(s: Server, name: str) -> str:
        code, body, _ = s.client.post(
            f"/api/jobs/{j['id']}/stages/render/run", {"knobs": {"plan": "frozen:tiny_a1", "name": name, "draft": 480}}
        )
        assert code == 202, body
        return str(body["record"])

    try:
        servers.append(first := Server(settings, tmp_path, "first"))
        rid = render(first, "one")
        servers.append(second := Server(settings, tmp_path, "second"))
        path = d / "stages" / rid / "stage.json"
        assert read_json(path)["server_pid"] == first.proc.pid and read_json(path)["state"] == "running"
        assert f"{rid}: left to the studio server that runs it (pid {first.proc.pid})" in second.log.read_text()
        wait_for(lambda: second.client.get(f"/api/jobs/{j['id']}")[1]["stages"] and read_json(path)["state"] == "done")
        rec = wait_record(d, rid)
        assert (rec["state"], rec["exit_code"], rec.get("note")) == ("done", 0, None)
        assert "re-attached" not in second.log.read_text()
        rid = render(first, "two")
        first.stop()
        path = d / "stages" / rid / "stage.json"
        assert read_json(path)["state"] == "running"
        assert second.client.get(f"/api/jobs/{j['id']}/stages/{rid}")[1]["state"] == "running"
        assert read_json(path)["server_pid"] == second.proc.pid
        rec = wait_record(d, rid)
        assert (rec["state"], rec["exit_code"]) == ("done", None) and "finished after a restart" in rec["note"]
        assert f"{rid}: pid {rec['pid']} still runs after a restart; re-attached" in second.log.read_text()
    finally:
        for s in servers:
            if s.proc.poll() is None:
                s.stop()
            print(s.log.read_text())  # pytest shows it when the test fails
