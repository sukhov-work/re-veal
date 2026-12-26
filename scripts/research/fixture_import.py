#!/usr/bin/env python3
"""Copy a photo pair into fixtures/ under a catalogue name (the studio's stage `import_fixture`, 2026-12-26).

  fixture_import.py --before A --after B --name <group>_<n> --out DIR

A becomes fixtures/<name>_S.<ext> and B fixtures/<name>_F.<ext>, each with the extension it has. The script writes
DIR/import.json last: the two copies with their sha256s and a draft row for fixtures/MANIFEST.md in its seven columns.
It never edits MANIFEST.md: a session fills the draft row and appends it (the owner's answer of 2026-12-26).

A name is refused when a photo of that name is in fixtures/ or when the catalogue has a row for it, since the photos
are gitignored and a fresh clone holds the rows alone. Both photos are copied to hidden .part files first and both
sha256s are checked, then each gets its name through a hard link, which never replaces a file. A part carries its run's
own name, so two runs of one new name never write into one file. A run that stops before import.json is written (a
refusal, a full disk, a SIGTERM) removes what it made, so fixtures/ holds both photos or neither.

Standard library only. A refusal prints one FAILED: line and exits 2, as reveal.py align does. fixtures/ is the folder
beside scripts/, two levels above this file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import signal
import sys
import tempfile
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"
NAME_RE = re.compile(r"^[a-z][a-z0-9]*_[0-9]+\Z")
COLUMNS = ("id", "before", "after", "mode", "class", "exercises", "expected")
"""The columns of the table in fixtures/MANIFEST.md, in its order."""
TO_FILL = "to fill"


class Refused(Exception):
    """A reason the operator reads after FAILED:."""


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def catalogued(name: str) -> bool:
    """Whether MANIFEST.md has a row for the name; one row may list several ids in its first cell."""
    try:
        lines = (FIXTURES / "MANIFEST.md").read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return False
    return any(ln.startswith("|") and name in [c.strip() for c in ln.split("|")[1].split(",")] for ln in lines)


def check(name: str, photos: list[Path]) -> None:
    if not NAME_RE.match(name):
        raise Refused(f"the name {name!r} is not <group>_<n>: lowercase letters and digits, one underscore, a number")
    if not FIXTURES.is_dir():
        raise Refused(f"there is no folder {FIXTURES}")
    for p in photos:
        if not p.is_file():
            raise Refused(f"File not found: {p}")
        if not p.suffix:
            raise Refused(f"{p.name} has no extension, and the readers pick their decoder by it")
    taken = sorted(q.name for side in ("S", "F") for q in FIXTURES.glob(f"{name}_{side}.*"))
    if taken:
        raise Refused(f"the name {name} is taken: fixtures/ holds {', '.join(taken)}")
    if catalogued(name):
        raise Refused(f"the name {name} is taken: fixtures/MANIFEST.md has a row for it")


def new_part(name: str, side: str) -> Path:
    """An empty hidden .part file that no other run writes into, with the mode a plain new file gets: the hard link
    hands the part's mode to the fixture, and mkstemp makes it 0600."""
    fd, path = tempfile.mkstemp(dir=FIXTURES, prefix=f".{name}_{side}.", suffix=".part")
    os.close(fd)
    mask = os.umask(0)
    os.umask(mask)
    os.chmod(path, 0o666 & ~mask)
    return Path(path)


def copy_pair(name: str, photos: list[Path], record: Path | None = None) -> list[dict[str, object]]:
    """Copies both photos, or neither: hidden .part copies, their sha256s, one hard link per name, and import.json
    under `record` last."""
    made: list[Path] = []
    rows: list[dict[str, object]] = []
    try:
        for side, src in zip(("S", "F"), photos, strict=True):
            want = sha256(src)
            part = new_part(name, side)
            made.append(part)
            shutil.copyfile(src, part)
            if sha256(part) != want:
                raise Refused(f"the copy of {src.name} differs from the original")
            rows.append(
                {
                    "from": str(src.resolve()),
                    "file": f"{name}_{side}{src.suffix}",
                    "sha256": want,
                    "bytes": part.stat().st_size,
                }
            )
        for row, part in zip(rows, list(made), strict=True):
            dest = FIXTURES / str(row["file"])
            try:
                os.link(part, dest)
            except FileExistsError:
                raise Refused(f"the name {name} is taken: fixtures/ holds {dest.name}") from None
            made.append(dest)
        if record is not None:
            write_record(record, name, rows)
    except BaseException:  # a SIGTERM arrives here as SystemExit: the pair is in the folder whole or not at all
        for p in made:
            p.unlink(missing_ok=True)
        raise
    for p in made[:2]:
        p.unlink()
    return rows


def draft_row(name: str, before: str, after: str) -> str:
    """The row in the table's own form, with the four columns nobody has measured yet marked."""
    return "| " + " | ".join([name, before, after, *[TO_FILL] * (len(COLUMNS) - 3)]) + " |"


def write_record(out: Path, name: str, rows: list[dict[str, object]]) -> None:
    before, after = rows
    (out / "import.json").write_text(
        json.dumps(
            {
                "name": name,
                "at": dt.datetime.now().isoformat(timespec="seconds"),
                "before": before,
                "after": after,
                "columns": list(COLUMNS),
                "row": draft_row(name, str(before["file"]), str(after["file"])),
            },
            indent=1,
        ),
        encoding="utf-8",
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Copy a photo pair into fixtures/ under a catalogue name.")
    ap.add_argument("--before", required=True, metavar="PHOTO", help="the BEFORE photo; it becomes <name>_S.<ext>")
    ap.add_argument("--after", required=True, metavar="PHOTO", help="the AFTER photo; it becomes <name>_F.<ext>")
    ap.add_argument(
        "--name", required=True, help="the pair's catalogue name <group>_<n>, for example match_6; a taken name is refused"
    )
    ap.add_argument("--out", required=True, metavar="DIR", help="where import.json is written")
    a = ap.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    photos = [Path(a.before), Path(a.after)]
    out = Path(a.out)
    try:
        check(a.name, photos)
        out.mkdir(parents=True, exist_ok=True)
        before, after = copy_pair(a.name, photos, out)
    except Refused as e:
        print(f"FAILED: {e}", flush=True)
        return 2
    row = draft_row(a.name, str(before["file"]), str(after["file"]))
    print(f"copied {before['file']} and {after['file']} into fixtures/; draft row: {row}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
