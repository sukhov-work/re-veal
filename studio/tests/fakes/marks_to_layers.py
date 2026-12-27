"""A fake scripts/research/marks_to_layers.py for the studio's unit tests: the real flags, the real files in the real
shapes, no picture opened. The tests read what the studio does with the tables; the script itself is tested by
test_marks_to_layers.py.

Every mark becomes an element of its own number above the base's highest id. A mark's fit and light are read from the
mark's row (`fake`: any keys of a tables.json row), so a test says what the marks look like. FAKE_FAIL="marks" ends the
run with a FAILED: line.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np

CANVAS = [64, 48]
SIDES = {"A": "S", "B": "F"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pair")
    ap.add_argument("out")
    ap.add_argument("--photo-a", required=True)
    ap.add_argument("--photo-b", required=True)
    ap.add_argument("--marks", default="")
    ap.add_argument("--base-layers", default="")
    ap.add_argument("--base-mattes", default="")
    ap.add_argument("--max-long", type=int, default=1920)
    a = ap.parse_args()
    out = Path(a.out)
    if os.environ.get("FAKE_FAIL") == "marks" or not Path(a.photo_a).is_file() or not Path(a.photo_b).is_file():
        print("FAILED: the fake refused the marks on purpose")
        sys.exit(2)
    if out.exists():
        print(f"FAILED: {out} exists: a set of tables is never overwritten")
        sys.exit(2)
    marks = json.loads(Path(a.marks).read_text())["marks"] if a.marks else []
    base: dict[str, Any] = {}
    for side, x in SIDES.items():
        f = Path(a.base_layers) / f"{a.pair}_{x}" / "layers.json" if a.base_layers else None
        base[side] = json.loads(f.read_text()) if f and f.is_file() else None
    first = 1 + max([0] + [int(e["id"]) for b in base.values() if b for e in b["elements"]])
    rows, tables = [], {}
    for m in marks:
        row = {"mark": m["id"], "side": m["on"]["role"], "element": first + int(m["id"][1:]) - 1, "group": "object",
               "label": m.get("label") or "", "colour": m.get("colour"), "meaning": m["meaning"],
               "partner": m.get("partner"), "surface": False, "share": 0.1, "outside_share": 0.0, "covered_share": 0.0,
               "box": [1, 1, 20, 20], "mean_L": 120.0, "fit": {}, "light": None, "inside": {}}  # fmt: skip
        rows.append({**row, **m.get("fake", {})})
    for side, x in SIDES.items():
        photo = f"{a.pair}_{x}"
        d = out / "layers" / photo
        d.mkdir(parents=True)
        mine = [r for r in rows if r["side"] == side]
        els = list((base[side] or {}).get("elements") or [])
        els += [{"id": r["element"], "label": r["label"], "group": r["group"], "area_share": r["share"],
                 "mark": r["mark"], "box": r["box"]} for r in mine]  # fmt: skip
        (d / "layers.json").write_text(json.dumps({"canvas": CANVAS, "elements": els, "photo": photo}))
        np.savez(d / "layers.npz", element=np.zeros((CANVAS[1], CANVAS[0]), np.uint16))
        tables[side] = {"photo": photo, "base": base[side] is not None, "elements": len(els), "painted": len(mine)}
    (out / "mattes").mkdir()
    doc = {"pair": a.pair, "canvas": CANVAS, "max_long": a.max_long, "first_id": first, "tables": tables, "marks": rows,
           "skipped": [], "crop": {"A": [0, 0, 64, 48], "B": [0, 0, 64, 48]},
           "marks_sha256": hashlib.sha256(Path(a.marks).read_bytes()).hexdigest() if a.marks else None}  # fmt: skip
    (out / "tables.json").write_text(json.dumps(doc, indent=1))
    print(json.dumps({"out": str(out)}))


if __name__ == "__main__":
    main()
