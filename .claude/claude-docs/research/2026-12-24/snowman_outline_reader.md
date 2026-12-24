---
reader: the owner and the next session, cold
shape: report
date: 2026-12-24
---
Provenance. An Opus 5.6 subagent at xhigh effort wrote this report on 2026-12-24, in the third round of the snowman loop (31 tool calls, 6.5 minutes). It read the same landmarks of the snowman's outline, face, hat, vest and gun in the three pinned stills 9, 10 and 11. It is copied verbatim from `benchmarks/runs/2026-12-24/snowman/agents/outline.md` (gitignored); its points are `outline.json` there. The tracked copy is `scripts/research/plans/pins/snowman_outline.json`, in which still 9's two eye points are the visible shaded hollows the report names (388, 320 and 470, 338), not the computed plug positions.
The record of the session is `benchmarks/2026-12-24-snowman.md`.

# Snowman landmarks read in k9, k10, k11 (`outline.json`; overlays `outline/overlay.png`, `outline/overlay_head.png`)
- **Face: the same face in all three photos.** The brow, nose, cheekbone, red mouth and wreath match. k10 and k11 show dark plugs in both eyes; in k9 fresh snow covers the plugs and most of the mouth.
- **The k9 eyes are the same two hollows as in k10, but `eye_l` and `eye_r` in k9 are computed, not read.** They mark where the plugs sit under the snow, from a fit of k11's head points onto k9 (`outline/eyes.py`).
- The visible shaded hollows in k9 are 12 to 15 px higher: (388,320) and (470,338). Use those to match dark area to dark area.
- **Fit onto k9 (6 head points):** k11 fits within 7 px. k10 misses by 20 px at the nose and 26 px at the nape, so one shift, turn and scale does not carry the k9 head into k10. The cause is a different camera position or a reading error at the nape.
- **neck2 is not one row, unlike the brief's definition.** `neck2_l` is the notch under the chin; `neck2_r` is the nape, about 100 px higher. The narrowest row (y 500 in k9) meets the mouth on the left.
- **contact_l** is the sharp lower-left corner of the ball. **contact_r** is the outer corner of the snow collar at the floor, not the ball itself.
- **head_l, head_r** follow the widest row; the outline is near vertical there, so they can slide about 14 px along it between photos.
- **k9:** no outline point hidden. `mouth` is estimated from the lip line; only its right corner (424,502) shows red.
- **k10 hidden:** `mid_l`, `neck2_l`, `vest_sl` (gun, glove), `neck1_r` (vest). These are estimates carried over from k9 and k11.
- **k10 vest is open**, so it has no V. `vest_v` is the point on the right panel's front edge, at the upper grey stripe, that forms the V in k11.
- **k11 hidden:** `contact_l` (bench), `mid_l` (gun, vest), `neck1_l`, `neck1_r` (vest).
- **vest_bl, vest_br** are the lowest corner of each panel. The right panel's outer hem corner is (808,985) in k10 and (826,1016) in k11.
- **chest** in k9 is the centre of the middle ball. The k11 V sits lower, where the middle ball meets the base: about (482,936) in k9, an estimate.
- **wreath_top** is the top of the large right berry cluster in all three. In k10 the highest point is another cluster, (510,116).
- **Gun:** `gun_body_l` is the gun's mid-axis at the snow's left outline. `gun_body_r` equals the muzzle; in k10 the muzzle ends on the body.
- **Gaps:** hidden points have no direct check. An edge scan agrees within 2 px at the head, the base and the k9 and k11 `neck2_r`. It locked onto the vest or the chin at k10 `mid_r`, k10 `neck2_r` and k11 `neck2_l`, which I read by eye.
- **Confidence: 78%** (visible points about 90%, hidden points and the k9 eyes about 55%); my estimate.
