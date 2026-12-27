---
reader: the main thread, the fix round, the next session; none saw this session
shape: report
date: 2026-12-27
---
# B5b: the sequence flow (clips and photos in one job)

In work. The line of an item appears below when the item is finished; what has no line is not done.

## Finished so far

- 17:52 `join_clips.py` has `probe FILE… --out DIR` (one `probe.json` and a small picture a file; a file that cannot be read
  keeps its place with its reason) and `stills SEQUENCE.json --out DIR` (the two frames of every joint in one process). Without
  the new flag it prints as before: builder B5a's 38 tests passed unchanged. The fake has both.

- 17:54 to 18:10: no shared file of the tree was edited while the main thread's acceptance runs. The flow is built in a private
  copy, `/private/tmp/claude-501/s/737861590267/scratchpad/b5b/w/work` (real copies, no link; its own git shows every change
  as `git diff`), and goes into the tree when `.git/wip-snapshots/acceptance_wave2_done` exists.
- 18:10, in the copy: the flow on the server (stages, the plan with its check, the joints' jobs, the chain that waits for them,
  restart and stop), the timeline's model and the HTTP routes. 41 tests in `test_sequence_flow.py`, 6 in
  `test_server_sequence.py`, 3 with the real script in `integration/test_sequence_script.py`, all green there.

## Contracts as built

## Shapes that differ from the brief, and why

## Tests and their mutations

## What I drove and observed

## Gates

## NOT done

## What the design text left open

## Processes started and stopped
