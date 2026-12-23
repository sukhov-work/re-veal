---
reader: the owner and the next session, cold
shape: report
date: 2026-12-24
---
Provenance. An Opus 5.6 subagent at xhigh effort wrote this report on 2026-12-24 as the first skeptic pass on the snowman loop (29 tool calls, 8.5 minutes), on a 276-frame render that is now kept under `round1/c1` in the run folder. It is copied verbatim from `benchmarks/runs/2026-12-24/snowman/agents/skeptic_c1.md` (gitignored). Its crops stay under `agents/skeptic_c1/` there. The main thread then made one fix round (the second pass's report says which points held).
The record of the session is `benchmarks/2026-12-24-snowman.md`.

NOT READY: the snowman's base slides left over frames 84-94 (still 8 to still 9), 45 px by registration and 17-35 px by eye, then returns in frames 99-103.

Clip: `snowman/c1/loop.mp4`, all 276 frames decoded, 89 looked at. Crops are in `skeptic_c1/`. "Still N" is `kN.png`. "By eye" means read off a crop, about 10 px either way.

| Severity | Frames | What is seen | Crop | Fix to try |
|---|---|---|---|---|
| BLOCKER | 84-94, 99-103 | The whole snowman slides left and down and shrinks 4 %, then comes back as the gun arrives. | `leg89.jpg`, `pivot_b.jpg` | Re-pin still 9 on still 8: 20-45 px right, 15-25 px up, scale up to x1.04. Choose the value by the floor contact, since body texture also turns with the view. Then check still 10. |
| BLOCKER | 269-275, 0-13 | A flash at the loop's closing: mean L 110, up to 140 at frame 0, down to 105 at frame 13. Below row 200 it is 103, 129, 94. The filled top band of still 1 (rows 0-159) is burnt white and yellow. | `close.jpg`, `keysA.jpg` | Lower the tone gain of still 1 until its mean L is about 108, and refill its top band from still 0. |
| MAJOR | 30-39 | Still 4's fill has a hard L-shaped edge across the left armchair: a horizontal line at y 493 and a vertical one at x 80. The chair's frame bar is broken at (80, 1020). | `seams.jpg`, `keysA.jpg` | Match the donor's tone in the overlap and feather 60-100 px; or drop still 4. |
| MAJOR | 130-141 | Two guns, two vests and a see-through head over the shrunken body; both guns are clear in 134-140. | `dis1112.jpg` | Cut this dissolve from 12 in-betweens to 4 or 5, `smooth` in place of `accel`. |
| MAJOR | 242-261 | Two yellow chairs side by side, about 110 px apart, clear in 248-256; armchair edges and legs double too. | `close.jpg` | Cut from 20 in-betweens to 6-8. |
| MAJOR | 5-11 | RIFE fails on the turned yellow chair: a smeared second backrest, and chair legs showing through the left armchair's seat. The ball fades in with a pale glow at its left edge (7-9). | `leg12.jpg` | A 5-frame dissolve for still 1 to 2; keep RIFE from still 2 on. |
| MAJOR | 146-157, 183-191, 201-209 | The thaw fades instead of melting. Head, gun and vest hang as a ghost above the body, and tile lines show through the body (185-189). The vest fades on the floor while a second one appears under the wreath (203-208). | `thaw1.jpg`, `thaw3.jpg`, `thaw4.jpg` | 5-6 in-betweens per leg and a short hold on stills 13, 14, 15; or a top-down wipe matte so that the body loses height. |
| MAJOR | 75-79 | The bottom ball shrinks from about 820 to 657 px wide (-20 %) in 5 frames, after growing 707, 790, 820 over stills 5, 6, 7. | `pivot_b.jpg`, `dis45_78.jpg` | Lower the scale of stills 6 and 7 by 8-10 %; the uncovered margin grows, so recheck the fills. |
| MINOR | 25-36 | The same ball grows 15 % from still 2 to still 4 (86 inliers). `pin.json` gives 310, 322, 352 px per tile for stills 2, 3, 4, so the tile scale is not constant. | `pivot_a.jpg` | Pin still 4 near 322; or drop it. |
| MINOR | 112-116 | The vest turns from salmon to red, and mean L below row 200 falls from 134 to 107. | `dis1011.jpg` | Lower still 10's gain and raise its saturation toward still 11. |
| MINOR | 48-62 | Still 6 is brighter than both neighbours: L 128, 139, 127. | `dis56_67.jpg` | Lower still 6's gain to about L 130. |
| MINOR | 52-58 | The mirrored bottom strip of still 6 shows a symmetric ink-blot pattern under the ball, axis near y 1578. | `seams.jpg`, `pivot_b.jpg` | Fill from still 5's floor. |
| MINOR | 80-88 | The mirror in still 8 folds the table edge into a false tip at (456, 1588). The frame's top cuts the wreath. | `seams.jpg`, `keysB.jpg` | Fill the strip from still 9; a 4 % smaller scale frees the wreath. |
| MINOR | 19-33 | Heavy fresh snow lands on the chairs and the ball, then vanishes: it reads as a step back. | `leg23_34.jpg` | Drop still 4. |
| MINOR | 147-153, 170-176 | The green table's edge bends into a wave while the wreath appears and moves. | `thaw1.jpg`, `thaw2.jpg` | Shorter legs. |

## Check 1: the base
Displacement at the pivot (594, 1458) from frame 82, by feature registration on the body:

| Frame | 84 | 86 | 88 | 90 | 92 | 94 | 98 | 107 |
|---|---|---|---|---|---|---|---|---|
| x, y (px) | 0, 0 | -7, 3 | -18, 6 | -32, 11 | -42, 14 | -45, 14 | -45, 17 | 6, 36 |
| inliers | 1459 | 1299 | 1099 | 688 | 513 | 547 | 478 | 19 (weak) |

| By eye, frame | 24 | 36 | 55 | 82 | 96 | 107 | 123 | 142 | 161 | 179 |
|---|---|---|---|---|---|---|---|---|---|---|
| body centre x | 605 | 587 | 600 | 593 | 576 | 585 | 574 | 614 | 591 | 578 |
| front edge y | 1530 | 1545 | 1530 | 1525 | 1555 | 1545 | 1545 | 1565 | 1550 | 1525 |

Spread by eye: 40 px in x, 40 px in y. Most off: still 9 by registration; still 12 by eye (+40 px in x against still 11). The floor holds within 0.3 px over stills 13, 14, 15.

## Check 6: tone (OpenCV 8-bit Lab means, neutral b = 128)
| Frame | 0 | 13 | 24 | 36 | 44 | 55 | 69 | 82 | 96 | 107 | 123 | 142 | 161 | 179 | 197 | 213 | 237 | 265 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L | 140 | 105 | 115 | 115 | 128 | 139 | 127 | 134 | 129 | 127 | 114 | 117 | 120 | 112 | 125 | 130 | 149 | 110 |
| b | 132 | 129 | 130 | 132 | 128 | 129 | 128 | 131 | 130 | 130 | 135 | 148 | 144 | 147 | 147 | 146 | 153 | 139 |

## Check 7: steps
No run is below 0.3; the lowest step is 0.5 at frame 128. Outside dissolves, only the still 8 to 9 leg passes 3 times its neighbour: 1.6 to 9.0 at frame 84, and 10.2 to 1.4 at frame 93. The slide itself is eased, so the cause of that jump is not confirmed.

## Not judged
- Playback at speed, the GIF, unsampled frames, `faces_per_frame`, and `pin.json` for stills 6 to 17. No fix was rendered.
- Fills: still 13's top at full size, and still 16's 28 px right strip. Still 7's strip shows a faint mirror and no line in `pivot_b.jpg`.
- Registration failed on stills 5, 6, 7, 11 and 12, so those rest on the eye. No cold read of this report was made.

Confidence: 80%
