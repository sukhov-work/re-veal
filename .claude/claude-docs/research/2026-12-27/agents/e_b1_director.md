# B1: the director (proposals, apply, rounds)

Started 16:09 on 2026-12-27. Status at 17:52: built and driven, with four paid runs. "He" is the owner, the only user of the studio.
Builders are named as in the design note `e_design.md`, section 10: F1 the changes and the chain, B2a the rules and
recipes, B2b the first cut, B4 the directed clip from marks, BW the editor's wiring. The child is the `claude` program that
`second_look.py` starts.

## Result

One press now makes Claude say which settings to change, another press applies a change and renders the draft, and a third
lets it go round by itself under two caps. Four real runs wrote seven proposals. All seven passed the studio's check,
and four were applied: three ended in a draft, one in a new job.

| Acceptance line | State |
|---|---|
| a look with two proposals, one out of range: one open, one refused with its reason | met, by test and in the page |
| apply with `render` ends in a draft whose record holds the value; the proposal reads `applied` | met, by test and by run 2 |
| an `improve` chain stops at READY in round 2, and at the cap of looks otherwise | met by test with the fake; the cap of looks also by run 4 |
| a `plan` run on a job without a clip gives one proposal that the studio's plan check accepts | met by test on a loop and a director job; run 3 is the real one |
| a real look on a pair's draft with his own brief, and on a loop's draft | met: runs 1 and 2 |
| the child's hooks and sandbox as before; the server opens no connection | the settings object is unchanged; one flag is new, `--max-budget-usd` |
| `make -C studio qa` and `make -C studio test` | green on the final tree: 1,528 unit tests at 17:51, and 1,597 passed with 1 skipped at 17:45 |

What is weak: the first directed clip of run 3 did what he asked only in part. The place changes well; the people do not
become the other people. See run 3.

| Asked of | What |
|---|---|
| the main thread | Decide whether he is told what leaves his laptop now. Until today a look sent the frames of the clips. Since today every look can also send copies of his photos (1,600 px on the long side), the pictures of his marks, the job's settings and plan, and what the studio measured. The hint of the stage says "what it sees"; the sentence for `AGENTS.md` below names each |
| builder B2a, or the text round | The rule `p32`, "Bring the front in thing by thing", proposes `parallax_push` 1.5 on a job whose only known things are painted. There 0 is right (run 3, and builder B4 measured a smear at 1.5). I did not change it |
| the main thread, before the acceptance drives | Nothing to do. Three of the drives write a request (`test_a1_loop_flow.py:297`, `test_b_pair_flow.py:206`, `test_c_wall_flow.py:255`). I read what they assert, and none of it moved |

## What was built

How it is turned off: `[revert: the commit]`. Without a `claude` program, or with `REVEAL_STUDIO_CLAUDE` naming a file that
does not exist, no run starts and the rules' cards stay. A job without `proposals.json` opens as before.

| File | What |
|---|---|
| `scripts/research/second_look.py` | two kinds of request; the checked list of proposals; the cap; the cost in the answer; reduced copies of the photos and the marks' pictures in the work folder; a director's plan read by the renderer (`--resolve-only`) before the answer counts |
| `scripts/research/second_look_brief.md`, `director_plan_brief.md` (new), `director_changes.md` (new) | the two briefs, and the part both share: what a proposal is, an example of each change, the table of what never to propose |
| `jobs/targets.py` (new) | what the director may change, and everything else a request gained |
| `registry/called.py` (new) | what a setting is called in a sentence, for the cards and the request |
| `jobs/proposals.py`, `views/proposals.py`, `server/routes_proposals.py` (new) | the proposals, their states, their words, the three routes |
| `runner/improve.py` (new) | a request with its layer tables made first, one press that applies and shows, the chains `improve` and `apply` |
| `web/js/look.js`, `web/css/look.css` (new) | the cards, the director's tab, the presses with their caps, `lookPlan()` |
| `registry/hints_look.py` (new) | 22 hints |

Small edits in shared files:

- Python: `jobs/grades.py` (the request), `jobs/candidates.py` (`verdicts` and its readers), `runner/chain.py` (`KINDS`,
  `ENDS`, `given`), `runner/argv_common.py`, `registry/common.py` (the knob `usd`), `registry/hints.py`,
  `server/routes.py`.
- The page: `web/index.html` (one sheet), `web/js/editor.js` (the director tab's mount and its count), `web/js/panels.js`
  (one mount in the Judge panel).

**For builder BW:** in `web/js/changes.js` I changed one expression of `drawSteps`: a step of the shared stage `look`
now shows its title. `chainRow` needed no edit, since you had built the reason of a chain that ended well already. In
`web/js/editor.js` the function `edAsk` and the press `ask` are gone; `edDirector` calls `lookTab` of `look.js`.

### Contracts as built

**The request** (`requests/skeptic_<stamp>.json` for a look, `plan_<stamp>.json` for a first plan) gained these keys. It is
written with a row a line. Sizes measured on real jobs: pair 24 KB, align 17 KB, loop 44 KB, loop plan 75 KB, director 65 KB.

| Key | Holds |
|---|---|
| `targets` | one row per setting: `{target, stage, key \| path, called, type, choices, range, usual, default, now, what}`. `range` is a rule, `usual` the span of accepted clips. A loop's plan row has `at`, the value at each place it stands. The last row is `technique` |
| `methods` | a loop only: the methods the plan does not use, each with its keys in short |
| `plan`, `waiting`, `differs` | the plan of now; his changes no run holds; where the clip was made with another value |
| `rulings` | the ruled-out values the settings of now hold. The whole table is `knowledge.never` |
| `knowledge`, `signals`, `marks`, `overlays`, `photos`, `caps` | as named; `caps` is `{"usd": 1.0}` |
| `pair`, `canvas`, `elements`, `painted`, `layers_dir`, `mattes_dir` | a director job only: the scene as the renderer reads it |

**The answer** gained `proposals`, `cost` `{cap_usd, usd, turns, ms}`, `left_out` (proposals beyond five) and, for a plan,
`note`. A proposal the script cannot read keeps its place with `problem`; a verdict is never lost with it.

**Routes** (`server/routes_proposals.py`):

| Route | Body | Answer |
|---|---|---|
| `GET /api/jobs/<id>/proposals` | | `{proposals, caps, last}`. Each proposal has `id`, `source`, `state`, `reason`, `refused`, `clip`, `words` `[{what, from, to, hint}]`, `record`, `opened` |
| `POST .../proposals/<pid>/apply` | `{render}` | the same, and `work`, `technique`, `run` `{record \| chain, part, note}`, `not_started` |
| `POST .../proposals/<pid>/dismiss` | | the same as GET |
| `POST .../requests/plan` | `{brief, caps}` | 201 as for `skeptic`; 409 while a loop is not lined up |
| `POST .../chain` | `{kind: "improve", caps: {looks, usd}, brief, clip, model}` | as builder F1's; `apply` is a kind too, started by an apply that needs two stages |

- A proposal's id is `<request>.<p1>`; a rule's is `rule_<row>-<hash of what it changes>`.
- `applied` is read from the pending changes and the records, which carry the proposal's id. A change he takes back opens
  its proposal again. `proposals.json` holds dismissals, jobs opened by a switch, and the rules' proposals he acted on.
- The job view's `look` gained `stamp`: read the proposals again when it is another one.
- **`lookPlan()`** in `web/js/look.js`, without arguments: starts a plan run on the open job with the words in the tab, and
  opens the tab. Builder B2b's bar calls it. I pressed that button for real (run 3).
- **Any builder:** `registry/called.py` `called_knob`, `called_set`, `called_plan` give a setting's name in words.

### Shapes that differ from the design note, and why

| Point | Built | Why |
|---|---|---|
| the amber button | on the first open proposal's "apply and render a draft", else on "direct it"; the bar's is drawn plain meanwhile | the main thread's ruling of today |
| `caps.looks` | counts every run of Claude in the chain. When nothing is proposed for the clip yet, the chain starts with a look, and that one counts too | the two numbers on the button then multiply to what a press can cost, but for the reply that crosses a cap |
| `from` | may be left out; the server fills in the value the request listed. For a whole plan it is always filled in | copying a plan costs tokens and can go wrong; a wrong `from` still reads as out of date |
| `now` | the value the next render takes, not the clip's; `differs` names each difference | the check compares `from` with the settings of now. With the clip's values, a proposal would read "out of date" whenever he changed something since |
| `render.steps` | a part is rendered for one step only; two or more render the whole draft | a part leaves the changes waiting and shows no hold |
| a switch of technique inside the rounds | ends the chain with a sentence | it opens another job, and that waits for his press |
| a director's plan | is checked inside the look's own run | a GET may not start a process, and the state then survives a restart |
| the photos | Claude gets reduced copies in its folder, for a look too | the child's reading rules stay as they were |
| a fourth press, "plan it anew" | a plan run on a job that has clips | a directed clip's beats cannot be changed one by one, so a new plan is the way |

## Tests and their mutations

`tests/test_proposals.py` is new with 29 tests; `test_look.py` keeps its 27 with four changed; `test_page.py` gained three.
I applied 38 mutations, one at a time, to a private copy without links (`scratchpad/b1/mutate.py`). 33 turned their test
red at once. Four stayed green and one pattern was not found: each of those five got a better test or a right pattern, and
all five are red now. Examples:

| File mutated | Example that turned red |
|---|---|
| `jobs/targets.py` | the container left out of the choice of `--set` rows |
| `jobs/proposals.py` | the check left out; `applied` read from the file alone; the clip's name in a rule's id |
| `jobs/candidates.py` | a draft's verdict standing on the full render of its name |
| `runner/improve.py` | READY not read; the first look not counted; another technique opened without a press |
| `second_look.py` | a bad proposal failing a paid run; the budget flag dropped; the renderer's check skipped; a photo's own path in the brief |
| `web/js/look.js`, `look.css` | two amber buttons; a press that sends no cap |

Pins of others that moved on purpose:

| Test | Now |
|---|---|
| `test_chain.py`, two rows of `test_an_unknown_kind_and_a_bad_cap_are_refused` | the list of kinds has `apply`; `improve` on a job without a clip is a 409. `polish` still proves that an unknown kind is refused |
| `test_work.py` | a draft may share its name with a full render (builder F1's refusal is lifted); both in one request stay refused |
| `integration/test_claude_help.py` | 13 flags of the child in place of 12; the script's `--usd` and the four flags of a director job |
| `conftest.py`, `test_registry.py`, `test_server.py` | the two new brief files, the hint table, the sheet and the routes |
| the fakes `claude.py`, `director_render.py`, `marks_to_layers.py` | proposals and plans; a thing the renderer cannot place; a painted element's box |

### Gates

| Run | Result |
|---|---|
| `make -C studio test`, 17:37 to 17:45 | exit 0: 1,597 passed, 1 skipped (`test_fits.py:113`, the deleted preps the integrator named), 7 acceptance tests left out |
| `make -C studio qa`, 17:45 to 17:51 | exit 0: 1,528 unit tests, ruff, mypy on 108 files, vulture, deptry, pip-audit, 3 import contracts, radon, prose |
| `make -C studio test`, 17:07 and 17:16 | one red each: `test_page.py` `test_a_stop_offers_its_ways_on_and_no_preset`, while builder B2b saved `web/js/next.js`. It was green again at 17:22, and I changed nothing for it |

I edited no file after 17:40. Other builders were still at work, so a later save of theirs is not covered.

## Real runs of the director (each with its cost)

Four were allowed and four were made: $2.69 at list price in all, by `claude-opus-5-6`. The brief guessed half a dollar
a run; they cost $0.49, $0.71, $0.82 and $0.67.

### Run 1, 16:34 to 16:35: a look at a pair's draft, with his own brief. $0.49 at list price, 63.8 s, 13 turns

Job `pair_mismatch_3_20261227-163341`, draft `snap-morph_1p5s` (480 px, 45 frames), brief "people in the middle of
frame a go to people in lounge in frame B", cap $1.00, request 23 KB.

- Verdict NOT READY. Note: "The people never go to the lounge: from frame 16 to 43 they fade out in place while the
  lounge people fade in through them, one face inside the flag."
- One proposal, and it passed the check: "Turn one person into another", frames 16 to 43, confidence medium, the change
  `{"target": "technique", "to": {"flow": "director", "recipe": "subject_becomes_subject"}}`. Its `why`: "Frames 16 to
  43: your people stay where they stand and fade, and lounge faces show through the flag and the painting. The present
  way only fades two whole pictures and cannot lead one person to another." Its `expect` says that two faces may still
  show at once, because the studio makes no generated still.
- Its report gives the reason for one proposal only: no knob pairs one person with another, he turned down every preset
  on unrelated photos, and `through_the_window` "carries a whole photo into a frame, not people to people".
- Applied over HTTP: 200, `technique` {job `director_mismatch_3_20261227-163527`, `opened` true}; the proposal then read
  `applied` with that job under `opened`.

### Run 2, 16:41 to 16:43: a look at a loop's draft, by a real click on "direct it" in the page. $0.71, 85 s, 22 turns

Job `loop_b1angel_20261227-163542` (the angel stills, made by the first-cut chain), draft `two_poses` (480 px, 34
frames), words "the move between the two poses is too quick; make it calmer", cap $1.00.

- Verdict NOT READY. Note: "The move is still too quick: her head, smile and cookie change in about a third of a second
  each way. The pictures between are mostly clean."
- Two proposals, and both passed the check:
  1. "Give the move more time, both ways", confidence high, frames 9 to 33: `/timeline/1/n` 8 to 14, `/timeline/3/n` 8
     to 14. "Frames 9 to 16 and 26 to 33: the left woman's head tilts, her smile opens and her cookie turns in 8 frames,
     a third of a second. The biggest changes fall on two single steps, 12 to 13 and 29 to 30."
  2. "A longer move, with a quicker smile", confidence medium, frames 12 to 30: the same two lengths, and on both legs
     `local` from null to `[{"box": [0.24, 0.515, 0.42, 0.59], "ease": "snap", "feather": 0.01}]`. "Frames 12 and 30:
     her teeth show pale pink through her lips for one frame each way. A longer move would keep that half-open mouth on
     screen longer, so her mouth gets a quicker pace of its own."
- It measured the box on the reduced copies of the stills, which it opened by itself.
- Applied by a click on the second card's "apply and render a draft": the draft `two_poses_v2`, 14.9 s. Its record
  (`20261227-164348_render`) names the plan `job:two_poses_v2`, `draft` 480, and four `changes`, each with `by`
  `director` and `proposal` `skeptic_20261227-164139.p2`. The saved plan's author is `director`; both legs have `n` 14
  and the `local` box. The first card then read "out of date: this is set already".
- The plan `angel_a2`, which he accepted, holds nearly the same repair: the box [0.26, 0.52, 0.41, 0.59] with `snap` and
  0.01, on legs of 12 frames. The way came from the fault table in the request, row `l16`: "Teeth fade in through closed
  lips", answered by "a box on the mouth with a fast ease of its own". The request held no numbers for a box; Claude saw
  the fault on this clip and measured the mouth itself.

### Run 3, 16:46 to 16:48: a first plan, by a real click on "let the director plan it". $0.82, 120 s, 17 turns

The pair job `pair_b1_lounge_20261227-164622` was made from the two photos of `mismatch_3` by path, so it has no frozen
plan and no catalogued table. Its first cut stopped: "The two photos share no geometry: 6 matched points, and 30 over
one plane are needed." I painted one colour on both photos through the marks' route: three men on A, two on B. Then I
typed his own sentence into the director's tab, set the cap to $2.00 and pressed the bar's button. The page opened the
sibling `director_b1_lounge_20261227-164646`, took the marks along and started the run there.

- One proposal, "Your men step into the lounge", state `open`. The renderer had read the plan before the answer counted:
  `resolve` {ok true, "the renderer found everything the plan names"}.
- The plan puts the yard into the lounge's window, on four corners it measured: (750,238), (1532,150), (1524,624),
  (750,624). It has two direct chains, `men_go_to_lounge` from 0.05 to 0.8 and `yard_becomes_garden` from 0.35 to 1.0.
  Its report says that the window clip he accepted used a generated still, and that none can be made here.
- "apply and render a draft" by a click: `b1_lounge_c1`, 90 frames, `unplaced` []. I looked at 12 frames. What holds:
  the camera draws back out of the yard, and the yard stands in the lounge's window and turns into the garden. What is
  wrong: a grey-green smear stands where the two marked men belong, from frame 26 to about 58, and the men of the yard fade
  inside the window; they do not become the two men in the lounge.
- The smear's cause is the known one of builder B4: the front starts outside the frame. The same plan with
  `parallax_push` 0 (`b1_lounge_c1-v2`, no paid run) has no smear on the eight frames I looked at. The plan brief says
  so now. No paid run has used that brief yet.
- He has seen none of these clips.

### Run 4, 17:03 to 17:04: one real round, by a click on "let it improve the clip by itself: 1 look, $1.00 each at most"

$0.67, 82 s. The loop job of run 2 again, put back on its first draft `two_poses`, so that the first proposal of run 2
was open. The chain had two steps and needed no press between them:

| Step | Note in the bar |
|---|---|
| render, 14.7 s | Round 1: "Give the move more time, both ways" is applied, and the draft two_poses_v3 shows it. |
| look | Round 1: Claude looks at two_poses_v3, for $1.00 at most. |

- The picture went over to the new draft by itself. The chain ended `done` with the reason in the bar: "One look was the
  cap. Claude still sees: The move is still quick: you see it for only about 0.4 seconds each way, and midway the left
  woman's teeth fade in through closed lips."
- Three new proposals, and all three passed the check: both lengths 14 to 24; the mouth's box on both legs with `snap`
  and feather 0.02; `margin` 0.04 on both legs. READY was never reached with the real program.

## What I drove and observed

My server on port 8411 and a headless Chrome on port 9411, at 1440x900 unless said. Presses were mouse events; the caps'
two select fields were set by script with their own change event. First with the fake child, then with the real one.

| Drive | Observed |
|---|---|
| "direct it" on a pair's draft (fake) | the request and the run went out in that order with `usd` 1; the tab then showed the verdict, one open card and one refused: "The clip's length is 0.1 to 10, not 50." |
| "frames 1 to 3" on a card | the playhead went to frame 1 |
| "apply and render a draft" | a draft of 1.2 s opened on the picture; the card read "applied", the other one "cannot be applied" |
| the rounds with 2 looks (fake) | look, draft, look; the bar: "2 looks were the cap. Claude still sees: ..." |
| "apply only", "dismiss" (fake) | one change waiting with the proposal's id, and the bar offers its render; the other card folds under "1 earlier proposal" |
| "open it only", "open that job" (fake) | a before-and-after job of the same photos opened, with no run in it; the second press led there again |
| "open it and let Claude plan it" (fake) | the directed job opened, his words went along, the plan stood as a card. The first try had lost the words; that is fixed |
| a plan with a part missing | the real renderer refused it, and the card said "cannot be applied" with its reason |
| "plan it anew" (fake) | a second plan request on a job that has a clip |
| "direct it" on a loop without a clip (fake) | one card, "no plan yet → 4 steps, 18 frames"; applied, it rendered with the real renderer |
| the Judge panel of the strip view | the same cards, with plain buttons |
| amber buttons on screen | one at every moment I asked, none while a run worked |
| the detector, tab at 2560x1440, 1440x900 and 1280x800, and the Judge panel | 0 findings on a loop, a pair and a director job; its control fired. It had found a skipped heading first, which is fixed |
| the proposals of all 113 jobs on disk, read-only | no error; 11 ms at most |
| the new parts of a request, built for the 98 jobs without marks, a look and a plan each where they apply (171), read-only | no error; 81 KB at most |
| console errors | none in eleven drives |

Jobs I made under `benchmarks/runs/2026-12-27/studio/`: `pair_mismatch_3_20261227-163341`,
`director_mismatch_3_20261227-163527`, `loop_b1angel_20261227-163542`, `pair_match_4_20261227-163853`,
`loop_b1plan_20261227-164101`, `director_b1_bar_lounge_20261227-164500`, `pair_b1_lounge_20261227-164622`,
`director_b1_lounge_20261227-164646`, `pair_b1_cards_20261227-172010`, `align_b1_cards_20261227-172025`,
`director_b1_cards_20261227-172042`. The answers in `pair_b1_cards` are written by hand, and those in the three jobs
`match_4`, `b1plan` and `director_b1_cards` are the fake's.

## What is NOT done

- **The cap in dollars was never reached by the real program.** Its flag and its result are documented
  (`error_max_budget_usd`, code.claude.com); the fake plays both. By that documentation the reply that crosses the cap is
  paid too, so a run can cost a little more than its button says. Backlog T181 can close on the cost and keep "what happens
  at his plan's limit or signed out", which is still UNVERIFIED.
- **The director's plan brief changed after run 3** (the front starts inside the frame when only painted things are known).
  The renders prove the value; no paid run has read the new sentence.
- **A before and after goes no rounds:** its export has no draft. The chain is refused with that reason. A look and its
  proposals work there by test only; no real run was made on that flow, and none on a finished directed clip.
- **A plan run that failed has no row in the next bar.** Its reason stands in the tab, in the transcript, and the request
  stays listed under "Waiting for Claude" until a later plan is answered.
- **The chain `apply` was not driven.** It runs a loop's line-up and then its draft, for a proposal that changes the
  line-up. Tests with the fakes cover it.
- The table of what never to propose stands in the request and in the brief, about 1,000 tokens twice.
- `make -C studio acceptance` is the main thread's to run. Its drives post a request and start no look, so none of them
  costs money.
- Documents for the records round: `STUDIO.md` sections 5 and 13, `ARCHITECTURE.md` (modules, scripts, sheets, fakes),
  `conventions/contracts.md` (the routes and shapes above), `conventions/studio.md` (the amber rule), `GUIDE.md`.

## What the design note did not settle

- Whether the cap of rounds counts the first look. I count it.
- What a round does when the best proposal is another technique. I stop and say so.
- What "stale" means for a value that is already the proposed one. The card says "This is set already."
- Whether READY WITH A NOTE ends the rounds. It does not: only READY does, or a look without a proposal.
- How a proposal names a setting. Hints are sentences, so I wrote the names down (`registry/called.py`).

## Text proposed for `AGENTS.md`

To replace the two sentences that begin "One stage's child does open a connection":

> One stage's child does open a connection, on the owner's press only (his order of 2026-12-27): `look` runs
> `scripts/research/second_look.py`, which starts the `claude` program. What it sees goes to Anthropic through the account
> that program is signed in with: the frames of the clips the request names, reduced copies of the job's photos, the
> pictures of his marks, and the request itself, which holds the job's settings, its plan and what the studio measured.
> One press may start several runs, one after another (the chain `improve`): never more than the number of looks on the
> button, and each ends at the dollars on the button (`--max-budget-usd`).

## Processes started and stopped

| Process | State |
|---|---|
| my studio server on port 8411: pids 33876, 39162, 39875, 40395, 41434, 41880, 45458, 47515, 49991, 96111, 16627, 43151, 48281, 54089, each with `caffeinate` | stopped; the last at 17:28 |
| my headless Chrome on port 9411: pid 39180, then 43074, then one more | stopped; the last at 17:28 |
| four paid runs of `claude`, as children of the server | ended by themselves |

Port 8380 was not touched. My scripts, screenshots and the mutation copy, which holds no link, are in
`/private/tmp/claude-501/s/737861590267/scratchpad/b1/`. One file of the tree was removed: a request of my own dry run,
`plan_20261227-164503.json` in my job `director_b1_bar_lounge_20261227-164500`. A reader without the session's
context read this report at 17:30, and what it could not resolve is reworded.
