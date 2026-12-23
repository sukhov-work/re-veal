---
reader: the owner and the next session, cold
shape: report
date: 2026-12-24
---
Provenance. An Opus 5.6 subagent at xhigh effort wrote this report on 2026-12-24 as the measuring reader of stills 00 to 08 of the snowman set (38 tool calls, 10.5 minutes). It is copied verbatim from `benchmarks/runs/2026-12-24/snowman/agents/reader_a.md` (gitignored). Its readings are `readings_a.json` there; the tracked copy of both readers' rows is `scripts/research/plans/pins/snowman_readings.json`.
The record of the session is `benchmarks/2026-12-24-snowman.md`.

# Readings for stills 00 to 08

All nine stills have a pivot, and every point sat on its target in one overlay check. Coordinates are in `readings_a.json`.
The weakest pivots are 07 (front of the contact hidden), 01 (carried from five floor points), 03 and 06.

## Per still
- 00: no snow. The pivot is carried from 02 through 11 tile-joint crossings (worst residual 7 px of 4384). The left table corner is just out of frame.
- 01: the pivot is carried from 02 through 5 tile-joint crossings (worst residual 6 px) and falls inside the frame. The near table corner is below the frame.
- 01 differs from the brief: a large snow ball is cut by the left frame edge. It stands left of the table, away from the pivot, so `body` is none.
- 02: the table hides the left end of the contact. The pivot uses the ball's centre line, its visible front contact and the contact width seen in 05, 06 and 08.
- 03: the same ball under fresh snow, with the same hidden left end. Snow overhangs the slab, so the table corners carry an error of about 0.01.
- 04: the table hides the left end. The ball reading and six floor points shared with 02 differ by 0.019 in x; the file holds their mean. The table is null because only one corner is in frame.
- 05: the contact is clear. One whole tile is given; two of its corners are joints extended under snow. One head box.
- 06: the ball stands on a ragged icy foot, so the ends of the contact are soft. The vertical is a mast only 0.04 of the height long.
- 07: snow in the foreground hides the front of the contact. Two head boxes. No level or vertical line.
- 08: the contact is clear. An icy skirt on the floor to the right is left out of the body.

## How the inferred points were made
- Pivots in 00 and 01: one camera model was fitted to the tile joints of 00, 01, 02 and 03 (shared focal length, square tiles).
- Check on the spot: on that tile grid the contacts of 02 and 03, read separately, are 0.1 tile apart. The contact of 05 falls 0.2 tile from that of 02, if its tile is the same one (assumed, not proven).
- Table quads in 00 to 03: a square parallel to the floor, fitted to the visible edges. Corners are where the straight edges meet, outside the rounded metal corners. `table_extrapolated` lists the hidden or inferred ones by index, from 0 at the near corner.
- Extra key `floor_tile_fit` in 00 to 03: one computed floor tile next to the pivot, in the corner order of the tile measured in 05. It is a fit, not a reading.

## Gaps
- Tile count in 01: a first loose fit put the two crossings under the left armchair at column -3.7. The file uses -3, as in 00. With the focal length fixed, the worst residual is 6 px for -3 and 32 px for -4. With -3, the right chair's front foot lands 0.1 tile from its place in 02.
- The depth (y) of the contact centre in 02, 03 and 04 is inferred, because the table hides the left end.
- Table: null in 04 to 08, where fewer than four corners can be placed.
- `level`: null in all nine; no roofline is seen square-on. `vertical`: null in 04, 07 and 08.
- The model's floor normal and the read verticals disagree by up to 2.5 degrees in 00 and 02. A sloped floor or fit error could cause it; the cause was not determined.
- `scipy` is not in the venv, so the fits ran on a small solver written for this job.

Confidence: 80%
