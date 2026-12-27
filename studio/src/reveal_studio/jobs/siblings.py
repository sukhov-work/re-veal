"""A switch of technique: the change `{"target": "technique", "to": {"flow": ..., "recipe": ...}}` (jobs/changes.py).

Another flow is another job. `open_sibling` makes one of the same photos, or finds the one an earlier press made, and
takes the marks along. Its job.json then names where it came from: `sibling_of`, the job the press was made in. Both
carry one `seq`, so the rail draws them as one scene. The same flow is a new start in this job: the recipe's values
become pending changes, and `recipe` null in another flow means "no technique named, let the first cut choose".

`<job>/choice.json` holds `{"answer": <recipe id>, "fit": <its reason>, "at": ...}`, the technique he pressed. A press
on a recipe is his yes to its question (registry/recipes.py `asks`), and the first cut reads it as such. It is a file
of its own because the director's rounds replace chain.json.

The marks go along when the photo is the same bytes. A mark on a clip's frame stays behind, since the new job has no
such clip, and so does a mark on a photo that has changed since: each is named with its reason. A sibling whose marks
he edited himself keeps them; `marks/copied.json` holds the sha256 of the copy, which says whether he did.

jobs/work.py calls this module inside a function, because jobs/marks.py imports that one.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, now_iso, read_json, sha256_file, write_json
from reveal_studio.jobs.marks import FILE as MARKS
from reveal_studio.jobs.marks import FOLDER, on_photo
from reveal_studio.jobs.store import create_director_job, create_pair_job, director_plans_of, find_job, job_dirs
from reveal_studio.registry.concepts import concept_in
from reveal_studio.registry.recipes import BY_ID, choose, partners, start_of
from reveal_studio.registry.signals import signals_for

CHOICE = "choice.json"
COPIED = f"{FOLDER}/copied.json"
TWO_PHOTOS = ("pair", "align", "director")


# ------------------------------------------------------------------ the check, which stores nothing


def shas(job: Json) -> list[str]:
    return [str(i.get("sha256")) for i in job.get("inputs") or []]


def check(job: Json, to: Json) -> None:
    """Refuses a switch this job cannot make: an unknown flow or recipe, a recipe of another flow, photos that are not
    two."""
    flow, recipe = to["flow"], to.get("recipe")
    if flow not in (*TWO_PHOTOS, "loop"):
        raise StudioError(f"a technique's flow is one of {[*TWO_PHOTOS, 'loop']}, not {flow!r}", 400)
    if recipe is not None:
        if recipe not in BY_ID:
            raise StudioError(f"no recipe is named {recipe!r}", 400)
        if BY_ID[recipe]["flow"] != flow:
            raise StudioError(f"{recipe} is a recipe of the {BY_ID[recipe]['flow']} flow, not of {flow}", 400)
    if flow == job["flow"]:
        if recipe is None:
            raise StudioError(f"this is a {flow} job already: name the recipe to start again from", 400)
        return
    n = len(job.get("inputs") or [])
    if flow == "loop":
        raise StudioError("a loop starts from a folder of photos: make a new job for it", 409)
    if n != 2:
        raise StudioError(f"this job holds {n} photos, and that technique takes two", 409)


# ------------------------------------------------------------------ his press


def answer_of(d: Path) -> str | None:
    """The recipe he pressed in this job, or None."""
    held = read_json(d / CHOICE)
    got = held.get("answer") if isinstance(held, dict) else None
    return got if got in BY_ID else None


def pressed(d: Path, job: Json, recipe: str | None) -> Json | None:
    """The recipe as this job's numbers call for it once he said yes to its question: its reason goes into the job the
    press opens, whose own files hold no reading of the photos yet."""
    if recipe is None:
        return None
    s = {**signals_for(d, job), "kind": BY_ID[recipe]["kind"]}
    return next((dict(c) for c in choose(str(job["flow"]), s) if c["recipe"] == recipe), None)


def keep_answer(d: Path, recipe: str | None, fit: Json | None = None) -> None:
    """Beside what the last first cut chose (`made`, runner/first_cut.py), which stays."""
    if recipe is not None:
        held = read_json(d / CHOICE)
        held = held if isinstance(held, dict) else {}
        write_json(d / CHOICE, {**held, "answer": recipe, "fit": fit, "at": now_iso()})


def drop_answer(d: Path) -> None:
    """Forgets the recipe he pressed, once he took its start values back: the page then names the one the clip was made
    with (`made`)."""
    held = read_json(d / CHOICE)
    if isinstance(held, dict) and "answer" in held:
        write_json(d / CHOICE, {k: v for k, v in held.items() if k not in ("answer", "fit", "at")})


CONTAINERS: dict[str, tuple[str | None, ...]] = {
    "through_the_window": ("quad", "rect"),
    "light_onto_light": ("disc",),
    "light_into_far_light": ("disc",),
    "subject_becomes_subject": (None, "none"),
}
"""What holds photo A at the start of a directed clip of each recipe (e_recipes_pairs.md F rows 5 to 8): a pane, a round
light, or nothing."""


def plan_for(recipe: str, state: Json) -> str:
    """What the director plan of a job's effective state is to a recipe:
    none     there is no plan yet, and his marks make one
    held     his marks made it, by this recipe, with its values
    takes    a frozen or a saved plan that makes this kind of clip: the recipe's start values go on it
    other    it makes another kind of clip, so the recipe's name and grade may not stand over its render"""
    plan = state["plan"]
    if plan is None:
        return "none"
    if isinstance(plan.get("rule"), dict):
        return "held" if plan["rule"].get("recipe") == recipe else "other"
    kind = ((concept_in(state) or {}).get("container") or {}).get("kind")
    if kind not in CONTAINERS.get(recipe, ()):
        return "other"
    return "other" if start_of(recipe, {}, state)["left_out"] else "takes"


# ------------------------------------------------------------------ the sibling


def _found(settings: Settings, job: Json, flow: str) -> tuple[Path, Json] | None:
    """The newest job of that flow that a press in this job opened, while it holds the same photos."""
    for d in reversed(job_dirs(settings)):
        held = read_json(d / "job.json") or {}
        if held.get("sibling_of") == job["id"] and held.get("flow") == flow and shas(held) == shas(job):
            return d, held
    return None


def _made(settings: Settings, job: Json, flow: str) -> Json:
    """A new job of that flow from this job's two photos. A catalogued pair stays one, so its plans and tables are
    found; every other pair goes by path."""
    fixture = job.get("fixture") or (job.get("pair") if "fixture" not in job else None)
    if flow == "director" and fixture and director_plans_of(settings, str(fixture)):
        return create_director_job(settings, str(fixture))
    a, b = (str(i["path"]) for i in job["inputs"])
    if flow == "director":
        return create_director_job(settings, a=a, b=b, seq=job["seq"])
    if fixture:
        return create_pair_job(settings, fixture=str(fixture), seq=job["seq"], flow=flow)
    return create_pair_job(settings, a=a, b=b, seq=job["seq"], flow=flow)


def leads(settings: Settings, d: Path, job: Json) -> bool:
    """Whether a press on a directed recipe leads to a clip: the pair has plans, a job of an earlier press is there, or
    two marks of one colour stand on the two photos."""
    fixture = job.get("fixture") or (job.get("pair") if "fixture" not in job else None)
    if fixture and director_plans_of(settings, str(fixture)):
        return True
    return _found(settings, job, "director") is not None or bool(partners(signals_for(d, job)))


def open_sibling(settings: Settings, d: Path, job: Json, flow: str, recipe: str | None) -> tuple[Path, Json, Json]:
    """The sibling's folder, its job and what the page says about it: {job, flow, recipe, opened, marks}. `opened` is
    false when an earlier press had made it."""
    found = _found(settings, job, flow)
    if found is not None:
        sd, sibling = found
    else:
        sibling = {**_made(settings, job, flow), "sibling_of": job["id"]}
        if job.get("joint_of"):  # the transition of a sequence's joint, made another way (jobs/sequence.py)
            sibling["joint_of"] = job["joint_of"]
        sd = find_job(settings, sibling["id"])
        write_json(sd / "job.json", sibling)
    marks = copy_marks(d, job, sd, sibling)
    log(f"{d.name}: {sibling['id']} {'is' if found else 'made'} its {flow} sibling, {marks['copied']} mark(s) taken")
    return sd, sibling, {"job": sibling["id"], "flow": flow, "recipe": recipe, "opened": not found, "marks": marks}


# ------------------------------------------------------------------ the marks


def _why_left(m: Json, there: list[str], d: Path) -> str | None:
    """Why a mark does not go along, as the page says it; None when it does."""
    who = f"The mark {m.get('label') or m['id']}"
    if not on_photo(m):
        return f"{who} stands on a frame of a clip, and the new job does not have that clip."
    i = m["on"]["index"]
    if i >= len(there) or m["image"].get("sha256") != there[i]:
        return f"{who} was painted on another photo than the one the new job holds."
    return None if (d / str(m["mask"])).is_file() else f"{who} has lost its picture on disk."


def copy_marks(d: Path, job: Json, sd: Path, sibling: Json) -> Json:
    """{copied, left: [sentence], kept}. `kept` is true when the sibling's own marks stand, because he edited them
    there."""
    held = read_json(d / MARKS)
    rows = held.get("marks") if isinstance(held, dict) else None
    if not rows:
        return {"copied": 0, "left": [], "kept": False}
    there = read_json(sd / COPIED)
    if (sd / MARKS).is_file():
        same = isinstance(there, dict) and there.get("sha256") == sha256_file(sd / MARKS)
        if not same:
            return {"copied": 0, "left": [], "kept": True}
    left, going = [], []
    for m in rows:
        why = _why_left(m, shas(sibling), d)
        if why is None:
            going.append(dict(m))
        else:
            left.append(why)
    if not going:
        return {"copied": 0, "left": left, "kept": False}
    (sd / FOLDER).mkdir(exist_ok=True)
    for m in going:
        mask = str(m["mask"])
        shutil.copy2(d / mask, sd / mask)
        request = mask.removesuffix(".png") + ".json"
        if (d / request).is_file():
            shutil.copy2(d / request, sd / request)
        # a loop's photos have no role and its marks no partner: here a photo is A or B, and one colour on both is one
        # thing. The layer tables and the align flow find a mark's photo by its role
        photo = sibling["inputs"][m["on"]["index"]]
        m["on"] = {**m["on"], "role": photo.get("role"), "name": photo.get("name")}
        m["partner"] = next((x["id"] for x in going if x is not m and x["colour"] == m["colour"]), None)
    write_json(sd / MARKS, {**held, "marks": going})
    write_json(sd / COPIED, {"from": job["id"], "at": now_iso(), "sha256": sha256_file(sd / MARKS)})
    return {"copied": len(going), "left": left, "kept": False}
