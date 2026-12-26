<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w5b_review_studio.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief R2: a review of today's studio work against the hard constraints (read-only; report `../c_review_studio.md`)

Type Review, tier Deep. The artifact: the studio package between commits b9ba734 and the working tree (`git diff b9ba734 -- studio scripts/research/fixture_import.py`, plus the uncommitted align panels: `git status --short`). Today it gained:
- seventeen leftovers of phase B (a changed runner rule: a record names its server);
- a fourth flow (align: Reveal's own features, a subject outline, a surface fit, an export, a copy of a pair into `fixtures/`);
- two wall stages on a research script (a completed export, a joint measure);
- a restructured page (a start screen, a next bar, a grouped strip, a folding inspector, a Judge panel, a drawing tool).

The intent it is judged against, read first: `../c_design.md` whole (decisions 1 to 50, the owner's answers, the ownership table); `STUDIO.md` sections 4, 5, 9 (row C) and 14; `.claude/conventions/studio.md`; `AGENTS.md` (the hard constraints; the studio's one exception for the fixture import, added today by the owner's answer). The builders' accounts are `../c_leftovers_build.md`, `../c_align_build.md`, `../c_wall_build.md`, `../c_page_build.md`, `../c_align_panels.md`: their claims are what you check. The shape of this review is `.claude/claude-docs/research/2026-11-05/b_review.md`.

A verdict per constraint, PASS, FAIL or CONTESTED, with `file:line` evidence:
1. The server binds 127.0.0.1 only and opens no connection; no module imports a tool, a research script or a model library (`.importlinter`); cv2 only in `media/`.
2. Every heavy call is a subprocess of the main venv with its argv recorded; no user text reaches a shell (the subject's outline, the keep boxes, the fixture's name, a plan's name, the paths of two photos: follow each from the route to the argv).
3. Originals are never modified or copied, with the one exception the owner approved: the import stage. Can it overwrite a fixture, write outside `fixtures/`, or run without his press? Is the name checked on the server, not only in the page?
4. The server writes only under `benchmarks/runs/` and the job folders (the annotations, the requests, the masks' cache, the Runner's links for the measure).
5. The job folder is the only state; the review gates hold (a page refuses an unjudged candidate unless overridden, and prints the override; the new one-press path in the next bar; an align job has no gate by design); a finished render or completed export is never overwritten (the `keep` flag).
6. The Runner's changed rules: the record's server (`server_pid`, `server_started`), the takeover under a lock, `after_done` for the import, the round written before `done`, the links made for `verify-after` and their cleanup, the grace of cancel. Look for a path that loses a finished output, finalizes a record twice, or leaves a record `running` for ever.
7. Restart reconciliation for the new stages (`align`, `render` of an align job, `finish`, `measure`, `import_fixture`).
8. The route table: every new route has a test that hits it; a wrong method, a wrong job id, a path with `..` and a body over the cap each answer as the conventions say; the file route still serves only what it served.
9. The page: no request leaves 127.0.0.1; no script, font or style is fetched from elsewhere; nothing a user typed is put into the page as HTML without escaping (a job's name, a fixture's name, a grade's text, a prompt, the outline's field, the gate's message); `localStorage` and `sessionStorage` hold no path or text that should not persist.
10. `tests/test_loop_snapshot.py` is untouched, and the loop, pair and director flows' own tests were not weakened (read the diff of every existing test file: a pinned value changed needs a dated reason).
11. One refutation attempt on your own verdict.

You may run read-only commands, the unit tests, and a server on a free port with your own lock on a clone or on the real tree without starting any stage. Edit nothing. Another agent drives the page at the same time; start no render.

Report: findings only. Each: `[BLOCKER | MAJOR | MINOR | NIT] file:line — title`, the impact, the evidence, the specific fix, `verifiedBy: source | computed | observed | UNVERIFIED`. Then the verdict per constraint, whether anything crossed `AGENTS.md`'s out-list, and the gaps.
