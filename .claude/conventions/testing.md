# Testing conventions — Reveal

The gate is `harness.py`: numbered assertions with synthetic inputs of known ground truth,
monkeypatched optional layers, and a real HTTP round-trip against the stdlib server. Coverage map:
`HANDOFF.md §7`, the one place the count lives. As of 2026-12-26: 108 passed, 0 failed, 118 s wall
(Apple Silicon, torch present, run alone; 82 checks took 62.7 s on 2026-09-13).

## Rules the existing checks follow — match them
- `check(n, desc, cond)`; numbers are stable and never reused. A new check takes the next number
  and lands in the lettered section it belongs to (A–R since 2026-12-26); a new capability opens the
  next letter (S…). Update the count and the coverage paragraph in `HANDOFF.md §7`, and only there
  (the count is volatile: every other mention points at it or says "as of <date>").
- Ground truth is constructed, not observed: `make_pair()` warps A by a known `true_h` with an
  exposure change and a changed-content patch; recovery is judged by `corner_err` against that H.
- Optional layers are exercised both ways: present (real call) and absent (monkeypatched `None`
  → the plain message, never a crash). Section B's `_FakeRawpy` is the pattern.
- The offline contract is tested by patching `socket.socket` to raise (check 81), not by trusting
  a flag.
- A calibrated scenario (section N, checks 56–58) states what strict must REFUSE and what loose
  must ALIGN; a new mode gets its own three: one strict refuses / new aligns, one genuinely
  perturbed pair, one that must still pass in strict. Section R (83–108, 2026-12-26) is the worked
  example: 86 and 87 (strict does not pass, or passes far off), 88 (a second plane), 89 (nothing
  repainted, strict still passes). It judges strict by its plane error, since a pass can sit on the
  wrong plane.
- A new mode or option also pins what must not move: check 83 compares `CFG`, `reshot`, `loose` and
  the keys of the status and the metrics with pinned copies, and check 93 compares the default
  stills byte for byte. A `CFG` or `loose` change therefore edits check 83 with its decision line.
- A check that needs the learned matcher sits in a block that says which numbers it skipped when
  the matcher is absent (sections Q and R). The last line of the run counts the skipped ones too.
- A guard is checked over every case it names, not one: check 103 tries each output name in all 24
  sets of mode, frame and options, and check 104 compares that list with the files runs really wrote.

## The second harness: `transitions_harness.py` (Gate 1b)
Same working method, its OWN check space (1–43 as of 2026-09-14, never reused either), ~8 s, no
port bound, may run alongside anything. Coverage paragraph and the paid mutation live in
`TRANSITIONS.md §5` (the volatile count lives there). Its pair generator (`affine_pair`) carries
the same exposure change and changed patch as `make_pair()` so the color path and the morph both
have work to do; its ground truth is the 2×3 affine that made B. Real mp4s are decoded with
`cv2.VideoCapture` frame by frame (count, size, fps, endpoints within yuv420p loss, seam
monotonicity, determinism across two CLI runs) — the pattern slice H3 will reuse for Reveal's export.

## Can this check FAIL? (mandatory for every new assertion)
Name the mutation that turns it red, and apply it once for one of them per slice. Refused shapes:
an absolute the current value already satisfies · a capture that cannot disagree with itself ·
a no-op that reads as success. Example from this repo: check 73 ("score no longer depends on raw
SSIM") is red if a SSIM term is added back — that is its mutation. In the transitions harness the
paid mutation (2026-09-13) was making `to_u8` truncate instead of round: checks 11, 20, 21, 24 went
red, reproducing the half-level endpoint step the fix removed.

## Measurement discipline for algorithm work
- Numbers need DISTINCT inputs and a stated method; the peripheral-SSIM ceiling is scene-dependent
  (`HANDOFF.md §3.4`), so compare a change pair-by-pair against the baseline row for the same pair,
  never across pairs.
- Timing is reported as wall seconds on a named machine with the working-copy size; sandbox
  numbers in `HANDOFF.md §8` are Linux x86, not this laptop.
- A benchmark row = `pair · mode · method · inliers · rmse_px · confidence · residual kept ·
  changed_pct · wall s` from `metrics.json` (`reveal.py align --out DIR` writes it). The sheet is
  backlog row T3 until it exists; until then a change's before/after numbers go in the DECISIONS line.

## Real-pair tier
`real-pair-VERIFIED` means a pair from the owner's fixture catalogue (`verify.md §fixtures`) went
through `align` or the page and the observed `metrics.json` is quoted. The harness cannot grant it.
