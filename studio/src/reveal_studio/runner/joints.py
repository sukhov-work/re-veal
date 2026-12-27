"""The transitions of a sequence, made one after another inside the sequence's own chain (2026-12-27).

The steps that bring a sequence up to date, for a draft (`first_cut`) and for the full size (`full`):

  read      the files no reading holds
  stills    the two frames of each joint that has none for the way it stands now
  joints    one step a joint: its transition is made in a job of its own, and the step waits for that job
  render    everything joined into one clip

Every step looks at the job as it is when its turn comes and passes when there is nothing to do, so the same chain makes
the first draft and each one after it, and a trim costs only the transition it moved.

A joint's step answers `Wait`: runner/chain.py leaves the step running and asks `carry_on` each time it moves the chain.
`carry_on` reads where the joint stands (jobs/sequence.py `view`) and starts what is missing, each thing once: a job
with its first cut where none was made of these two frames, the same settings again for another length or for the full
size. It keeps nothing in memory. The runner tells the sequence when something in a joint's job ended
(runner/process.py), and every read of the sequence asks too, so a chain whose server is gone goes on with the next one.

How a joint's step ends:
- its transition is made: `done`, with the clip's name;
- its job stopped with a question for him (two frames without shared geometry), a run of it failed, or he stopped it
  there: `done` with the reason, and a plain cut stands at that joint. The next draft tries the last two again;
- another length could not be made: `done` with the reason, and the transition stays as it was until the next draft;
- the server stopped while its job ran and the run was lost: the chain ends `failed` and names the joint, since a cut
  that only a restart put there would look like an answer. The next press goes on from there.

A joint whose frames moved gets a new job, with the settings of the one before: his marks and the clips he made there
belong to other frames and stay with them. It is made here, when a run needs it, and never by an edit or a drag.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, read_json, write_json
from reveal_studio.jobs.grades import keep_clip
from reveal_studio.jobs.records import records
from reveal_studio.jobs.sequence import bind, older_job, shown_clip, unread, view
from reveal_studio.jobs.siblings import answer_of, keep_answer
from reveal_studio.jobs.store import create_pair_job, find_job, load_job
from reveal_studio.jobs.work import effective
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.recipes import BY_ID
from reveal_studio.registry.sequence import neighbours
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.argv_sequence import names, unreadable
from reveal_studio.runner.choosers import CHOOSERS, Choice, Pass, Stop, Wait, free_run_name, prepare, start

if TYPE_CHECKING:
    from reveal_studio.runner.process import Runner

DRAFT = 480
LIVE = ("running", "cancelling")
STOPPED = "you stopped its render"
NOT_KNOBS = ("name", "draft", "max_long", "seconds", "anchors")
"""What a new job of a joint does not take over from the clip before it as it was: where a clip goes, its size, its
length (the clip's own is taken), and the matched points, which lie on the photos of the job they were set in."""


# ------------------------------------------------------------------ the steps


def sequence_steps(runner: Runner, d: Path, job: Json, draft: int) -> list[Json]:
    """The chain of a sequence, as it stands now: a joint with a plain cut that he asked for has no step."""
    from reveal_studio.runner.first_cut import step  # it imports this module

    plan = _plan(runner, d, job)
    asked = plan.get("joints") or {}
    made = [jid for jid, _, _ in neighbours(plan["items"]) if asked.get(jid) != 0]
    return [
        step("read", "read_files"),
        *([step("stills", "joint_frames")] if made else []),
        *(step("joints", "joint", {"joint": jid, "draft": draft}) for jid in made),
        step("render", "join_all", {"draft": draft}),
    ]


def full_size(runner: Runner, d: Path, job: Json, caps: Json) -> list[Json]:
    """The chain `full`: the transitions and the clip at the sequence's own size."""
    if job["flow"] != "sequence":
        raise StudioError("the chain `full` joins a sequence; another job renders its clip in one run", 400)
    return sequence_steps(runner, d, job, 0)


def _plan(runner: Runner, d: Path, job: Json) -> Json:
    plan: Json | None = effective(runner.settings, d, job)["plan"]
    if plan is None:
        raise StudioError("this job has no sequence yet", 409)
    return plan


def _view(runner: Runner, d: Path, job: Json) -> Json:
    return view(runner.settings, d, job, _plan(runner, d, job))


def read_files(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Pass | Stop:
    rows = unread(d, job, _plan(runner, d, job))
    if not rows:
        return Pass("Every file is read already.")
    return Choice({}, f"{_count(len(rows), 'file')}: {', '.join(r['name'] for r in rows)}.")


def joint_frames(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Pass | Stop:
    v = _view(runner, d, job)
    why = unreadable(v)
    if why:
        return Stop(why)
    late = [j for j in v["joints"] if j["key"] and not j["stills"]]
    if not late:
        return Pass("The frames at the joints are there already.")
    return Choice({}, f"The two frames of {_count(len(late), 'joint')}, in the shape {_shape(v)}.")


def join_all(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Stop:
    v = _view(runner, d, job)
    why = unreadable(v)
    if why:
        return Stop(why)
    got = prepare(runner, d, job, stage_def("sequence", "render"), step.get("knobs") or {})
    made = sum(1 for j in v["joints"] if j["clip"])
    cuts = len(v["joints"]) - made
    parts = [_count(len(v["items"]), "photo or clip", "photos and clips"), _count(made, "transition")]
    parts += [_count(cuts, "plain cut")] if cuts else []
    note = f"{', '.join(parts)}; {_shape(v)}: {v['canvas']['why']}."
    return Choice(got.knobs, note, got.extra, got.saved)


def _shape(v: Json) -> str:
    c = v["canvas"]
    return f"{c['size'][0]}×{c['size'][1]} at {c['fps']:g} frames a second"


def _count(n: int, one: str, many: str = "") -> str:
    return f"{n} {one if n == 1 else many or one + 's'}"


# ------------------------------------------------------------------ one joint


def joint(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Pass | Wait | Stop:
    """The chooser of a joint's step: nothing to do, or the wait that `carry_on` goes through."""
    v = _view(runner, d, job)
    j = _joint_of(v, step)
    if j is None:
        return Pass("This joint is not in the sequence any more.")
    if j["state"] in ("cut", "unread"):
        return Pass(j["why"])
    who = names(v, j)
    if _enough(j, step):
        return Pass(f"Between {who}: {_said(j)}")
    if j["state"] == "none" and j["asks"]:
        return Pass(f"Between {who}: a plain cut. {j['why']}")
    if not j["stills"]:
        return Stop(f"The two frames between {who} are not written. Something changed meanwhile: make the draft again.")
    return Wait(f"Between {who}.", "joint")


def _joint_of(v: Json, step: Json) -> Json | None:
    return next((j for j in v["joints"] if j["id"] == step["knobs"]["joint"]), None)


def _enough(j: Json, step: Json) -> bool:
    """Whether the joint's transition will do: a draft join takes a draft of it."""
    return j["state"] == "ready" or (j["state"] == "draft" and bool(step["knobs"]["draft"]))


def _said(j: Json) -> str:
    c = j["clip"]
    return f"{c['name']}, {c['seconds']:g} s{', the clip you kept' if c['kept'] else ''}."


def carry_on(runner: Runner, d: Path, st: Json) -> tuple[bool, str | None]:
    """Moves a joint's step on: (whether it still waits, why the chain has to end here or None). It writes the step's
    `state`, `note`, `job` (where the work goes on) and `tried`. The caller holds the sequence's chain lock; a joint's
    job has a lock of its own, and nothing that holds that one asks for this one."""
    job: Json = read_json(d / "job.json")
    who = ""
    while True:  # each thing is tried once, so this ends
        j = _joint_of(v := _view(runner, d, job), st)
        if j is None or not j["key"]:
            return _end(st, "The sequence changed meanwhile, and this joint is gone.")
        who = names(v, j)
        at = {x for x in (st.get("job"), j["job"], (j["clip"] or {}).get("job")) if x}
        for jid in sorted(at):  # what he started there himself is waited for too
            if _runs(runner, jid):
                st["job"] = jid
                return True, None
        if _ended(runner, d, st) == "lost":
            return False, f"The transition between {who} was not finished: {_lost()}. Press again to go on from there."
        j = _joint_of(_view(runner, d, job), st)  # what ended may have left a clip
        if j is None or _enough(j, st):
            return _end(st, f"Between {who}: {_said(j)}" if j else "This joint is not in the sequence any more.")
        act = "cut" if j["clip"] is None else "again"
        if act in st.setdefault("tried", []):
            return _end(st, _gave_up(who, j, st))
        if not j["stills"]:
            return _end(st, f"The two frames between {who} changed meanwhile. The next draft makes their transition.")
        st["tried"].append(act)
        try:
            (_first_cut if act == "cut" else _once_more)(runner, d, job, j, st)
        except StudioError as e:
            st["reason"] = str(e)


def _end(st: Json, note: str) -> tuple[bool, None]:
    st["state"], st["note"] = "done", note
    return False, None


def _gave_up(who: str, j: Json, st: Json) -> str:
    """Why a joint ends without what was asked of it: a plain cut, or the clip that was there before."""
    why = sentence(str(st.pop("reason", None) or j["why"]))
    if j["clip"] is None:
        return f"Between {who}: a plain cut. {why}"
    what = "the draft of its transition stands in" if j["state"] == "draft" else "its transition stays as it was"
    return f"Between {who}: {what}. {why}"


def sentence(text: str) -> str:
    text = text.strip()
    return text[:1].upper() + text[1:] + ("" if text.endswith((".", "!", "?")) else ".")


def _lost() -> str:
    from reveal_studio.runner.chain import LOST  # it imports this module

    return LOST


# ---- what a joint's job does


def _runs(runner: Runner, jid: str) -> bool:
    """Whether the joint's job still works, once its chain and its records are read as this server finds them: a run
    whose server is gone is finished from its files or lost here."""
    from reveal_studio.runner.chain import advance  # it imports this module

    try:
        d = find_job(runner.settings, jid)
    except StudioError:
        return False  # he deleted it
    recs = [runner.reconcile(d, r) if r["state"] in LIVE else r for r in records(d)]
    c = advance(runner, d)
    # a child of this server leaves `procs` once its record and its md5s are on disk (runner/chain.py)
    return (c is not None and c["state"] == "running") or any(
        r["state"] in LIVE or (d.name, r["id"]) in runner.procs for r in recs
    )


def _ended(runner: Runner, d: Path, st: Json) -> str | None:
    """How the work this step started ended: `lost` when a server stopped under it, else None. A run that failed
    leaves its reason in the step, and one that made a kept clip again keeps the new one. A length is noted here, once
    its run is over: one that was lost, or that he stopped with the whole sequence, still waits for the next press."""
    if not st.get("job") or not (st.get("run") or st.get("chain")):
        return None
    try:
        jd = find_job(runner.settings, st["job"])
    except StudioError:
        return None
    if st.get("chain"):
        c = read_json(jd / "chain.json") or {}
        return "lost" if c.get("id") == st["chain"] and c.get("stopped") == _lost() else None
    rec = next((r for r in records(jd) if r["id"] == st["run"]), None)
    if rec is None or rec["state"] == "lost":
        return "lost"
    asked = st.pop("asked", None)  # the length this run was for, and the two frames it is of
    if rec["state"] != "done":
        st["reason"] = STOPPED if rec["state"] == "cancelled" else rec.get("reason") or f"the run {rec['state']}"
        if asked:
            bind(d, asked["key"], {"short": {"seconds": asked["seconds"], "why": sentence(st["reason"])}})
        return None
    if asked:
        bind(d, asked["key"], {"seconds": asked["seconds"], "short": None})
    if st.pop("keep", None):
        clip = {"kind": "draft" if rec["knobs"].get("draft") else "full", "name": Path(rec["out_final"]).name}
        keep_clip(runner.settings, jd, read_json(jd / "job.json"), clip)
    return None


def _first_cut(runner: Runner, d: Path, job: Json, j: Json, st: Json) -> None:
    """The joint's job, made when these two frames have none, and its first cut."""
    from reveal_studio.runner.chain import start_chain  # it imports this module

    jid = j["job"] or _open(runner, d, job, j)
    if j["asked"]:
        _start_with(runner.settings, jid, {"seconds": j["asked"]})
    jd, made = load_job(runner.settings, jid)
    bind(d, j["key"], {"joint": j["id"], "job": jid, "seconds": j["asked"], "short": None})
    st["job"], st["run"] = jid, None
    st["chain"] = start_chain(runner, jd, made, {"kind": "first_cut"})["id"]


def _open(runner: Runner, d: Path, job: Json, j: Json) -> str:
    """A pair job of the joint's two frames. It starts from the settings of the transition that was made of the frames
    before, and from the technique he pressed there."""
    settings = runner.settings
    a, b = (str(d / j["stills"][x]) for x in "ab")
    seq = f"{job['seq'][:44]}_{j['id'].replace('-', '_')}"
    made = create_pair_job(settings, a=a, b=b, seq=seq)
    nd = find_job(settings, made["id"])
    frames = {x: _picture_name(d, job, j, x) for x in "ab"}
    for row, x in zip(made["inputs"], "ab", strict=True):
        row["name"] = frames[x]
    write_json(nd / "job.json", {**made, "joint_of": {"job": job["id"], "joint": j["id"], "key": j["key"]}})
    was = older_job(d, j["id"], j["key"])
    clip = shown_clip(settings, was) if was else None
    if was and clip and clip["flow"] == "pair":
        _start_with(settings, made["id"], _settings_of(runner, was, clip))
        answer = answer_of(find_job(settings, was))
        if answer and "marks" not in BY_ID[answer]["needs"]:  # his marks lie on the frames before
            keep_answer(nd, answer)
    log(f"{d.name}: {made['id']} makes the transition {j['key']}" + (f", as {was} did" if was else ""))
    return str(made["id"])


def _picture_name(d: Path, job: Json, j: Json, side: str) -> str:
    """What the joint's job calls its photo: the file it comes from, with the frame's number for a clip. It stays a
    .png, since the page and the tools tell a photo by its name's end."""
    doc = read_json((d / j["stills"][side]).parent.parent / "stills.json") or {}
    row: Json = next((x[side] for x in doc.get("joints") or [] if x["id"] == j["key"]), {})
    link = next((i for i in job["inputs"] if i["link"] == row.get("file")), None)
    stem = Path(link["name"]).stem if link else side
    return f"{stem}{'' if row.get('frame') is None else ', frame ' + str(row['frame'])}.png"


def _settings_of(runner: Runner, was: str, clip: Json) -> Json:
    """The settings of the clip that stood here before, its length among them; an older version's key is left out."""
    od = find_job(runner.settings, clip["job"])
    rec = next((r for r in records(od) if r["id"] == clip["record"]), None)
    known = {k["key"] for k in stage_def("pair", "render")["knobs"]} - set(NOT_KNOBS)
    held = {k: v for k, v in ((rec or {}).get("knobs") or {}).items() if k in known}
    return {**held, "seconds": clip["seconds"]}


def _start_with(settings: Settings, jid: str, knobs: Json) -> Json:
    """Puts settings that the job's first cut takes over a recipe's into its job.json (`start`, runner/first_cut.py
    pair_recipe). A waiting change could not say them: one that equals the registry's default is no change."""
    d, job = load_job(settings, jid)
    job = {**job, "start": {**(job.get("start") or {}), **knobs}}
    write_json(d / "job.json", job)
    return job


def _once_more(runner: Runner, d: Path, job: Json, j: Json, st: Json) -> None:
    """The settings of the clip that stands at the joint once more, for another length or in full. The changes that
    wait in that job stay there: they are his next clip, not this one."""
    settings, clip = runner.settings, j["clip"]
    cd, made = load_job(settings, clip["job"])
    rec = next((r for r in records(cd) if r["id"] == clip["record"]), None)
    if rec is None:
        raise StudioError("no run of its job made this clip, so its settings are not known", 409)
    stage, draft = stage_def(made["flow"], "render"), int(st["knobs"]["draft"])
    longer = j["state"] in ("length", "short")
    seconds = j["asked"] if longer else rec["knobs"].get("seconds")
    given = {**rec["knobs"], "name": "", "draft": draft, "seconds": seconds}
    if not draft:
        given["max_long"] = max(_view(runner, d, job)["canvas"]["size"])
    knobs = coerce(stage, {k: v for k, v in given.items() if k in {x["key"] for x in stage["knobs"]}})
    with runner.starting(cd):
        knobs["name"] = free_run_name(runner, cd, made, stage, knobs)
        ran = start(runner, cd, made, stage, Choice(knobs, ""), {"changes": []})
    st["job"], st["run"], st["chain"] = clip["job"], ran["id"], None
    st["asked"] = {"key": j["key"], "seconds": j["asked"]} if longer else None
    st["keep"] = longer and bool(clip["kept"])


def stop_waiting(runner: Runner, st: Json) -> None:
    """Stops what a joint's step started in the joint's job, when the sequence's chain is stopped while it waits. A
    run he started there himself goes on."""
    from reveal_studio.runner.chain import cancel_chain, read_chain  # it imports this module

    if not st.get("job"):
        return
    try:
        d = find_job(runner.settings, st["job"])
        if st.get("run"):
            runner.cancel(d, st["run"])
        elif st.get("chain") and (read_chain(d) or {}).get("id") == st["chain"]:
            cancel_chain(runner, d)
    except StudioError as e:  # it ended by itself in between, or its folder is gone
        log(f"{st['job']}: {e}")


CHOOSERS |= {"read_files": read_files, "joint_frames": joint_frames, "joint": joint, "join_all": join_all}
