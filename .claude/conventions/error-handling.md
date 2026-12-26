# Error handling — Reveal

- One exception class for pipeline failures: `AlignError` (`reveal.py:227`) carrying an
  operator-readable message. `run_alignment` turns it into `job.fail(msg)`; anything else is
  logged with a traceback and becomes "Unexpected problem …". Never let a stack trace reach the page.
- Optional layers announce themselves: `pillow_heif`, `rawpy`, `imageio_ffmpeg`, torch/kornia each
  import inside `try/except` and record `_X_ERR`; `cmd_check` prints the whole matrix; a missing
  layer yields a plain "install …" message at the point of use, never a crash and never a silent
  `None` (that exact shape hid the learned matcher for three releases, `HANDOFF.md §5b`).
- Degrade paths are visible: every fallback in the estimation ladder logs its engagement at INFO
  (`arbitration: … -> peripheral SSIM …`, `ECC drifted … keeping feature transform`). A new
  fallback follows suit and names a first-fire watch in the handover.
- Guards stay: the sanity gate, the ECC trust region, the residual cap and the manifest gate are
  detectors; when one fires on a legitimate case, fix what violated the condition, never widen the
  detector in place (`AGENTS.md` hard constraints; `HANDOFF.md §9.8`).
- HTTP: `_err(code, msg)` for every client error; job ids are regex-gated; downloads only from
  the fixed allow-list; body cap 2 GiB; unknown `mode` falls back to `reshot` (check 62) — a bad
  value degrades, it does not 500. One known mode is refused: `mode=surface` answers 400 and leaves no job, because an
  upload carries no outline (check 85, 2026-12-26).
- Name the cause, not the symptom. A `None` from the learned matcher can mean "no match" or "the
  matcher failed"; the mode `surface` runs it on the self-test pair to tell them apart (check 108).
  A limit of the method (an outline too small for the match windows) is tested before the work and
  says its sizes (check 107).
- Originals: a command that takes an output folder refuses, before it writes, a run that would
  replace one of its inputs (`keep_originals`, checks 103 and 104).
- Network: the runtime raises `AlignError("run ./setup.sh --learned")` rather than downloading
  (check 82). Any new dependency that fetches at first use is a bug by definition.
