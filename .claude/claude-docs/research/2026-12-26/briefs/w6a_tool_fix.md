<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w6a_tool_fix.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. -->

# Brief T2: the fix round of the slice of `reveal.py` (a builder; you own `reveal.py` and `harness.py`; report `../c_tool_fixes.md`)

Type Fix, tier Standard. A Fable review of commit 8a82c97 is in `../c_review_tool.md`: 1 MAJOR, 6 MINOR, 9 NIT. Read it whole, then the design it was judged against (`../c_design.md` Part 4) and the builder's report (`../c_tool_build.md`). You fix what is listed below, minimally, each with a harness check that names its red-making mutation; apply the mutation for the MAJOR and for at least two others.

## What you fix
1. **The MAJOR** (invariant 2, originals never modified): `align` must never write over an input photo. Before any file is written, compare every path the run will write (in every mode, with every option) with the two input photos' resolved paths, and refuse with a `FAILED:` line that names the file and says to choose another `--out`. This covers the hole that predates the slice (`before.jpg` in the photos' folder) and the one the slice added (`after.png`). A run that writes nowhere near its inputs keeps its bytes: prove it with the byte-identity commands of `../tool_baseline/` (`compare.sh`). The page's own job folders cannot collide; say why in the report, or guard them too if they can.
2. The three refusals that name the wrong cause: a learned matcher that fails at run time is not "no common relief"; a subject or a photo too small for the windows says so with the sizes; each message names what the operator can do.
3. Check 98's false clause (`H` maps the points within `rmse_px`): assert what is true (the count equals `metrics.inliers`; the clause only where ECC gave no result), as the review proposes.
4. The four refusals of the mode without a check: add them to section R.
5. The NITs that are one line each. A NIT that needs a design choice is listed in your report, not made.

## What you do not change
- The floor of 0.85 on the held-out share and the floor of 12 held-out windows: the review contests their derivation. Both stay; quote the review's numbers in your report so the main thread can record them.
- `reshot`, `loose`, every `CFG` default, the outputs of the default path in every case where no input is overwritten.
- Nothing under `studio/`, `.claude/`, `models/`, `scripts/`.

## Gates and report
Gate 0, `harness.py` whole and alone under `caffeinate -i` (state the new count), `reveal.py check`, `transitions_harness.py`, `transitions.py check`; `match_4` in `reshot` keeps 481, 0.79 px, 94 and the stills' md5s 27c57e6703f827d0c3bb353ab0a8e09d and 6691c6d40d276019409ce5ecc075e29e; `wall_1` in `surface` keeps its `H.npy` md5 70a3dc5d3da0e7f7769f9a97bf471a4a. The studio's fake and registry read the tool's `--help`: if you change a help line or an option, say so. The report: each finding FIXED with `file:line` and its check, or NOT FIXED with the reason; the mutations applied; the gates; the byte-identity table; the documents to sync. Another builder is fixing the studio's page and package at the same time: leave `studio/` alone. Never commit; no git command that changes the working tree.
