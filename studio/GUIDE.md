# Reveal studio: start and use it

The studio makes a first clip from the photos you pick, with one press, and you change that clip on one screen. This page is
as of 2026-12-27, 22:00, after that evening's round of repairs. Restart the studio once to get them.

## Start

1. Stop the old server with Ctrl-C in its terminal, if one runs. It keeps the old code until you start it again.
2. Run `make -C studio install` after an update.
3. Run `make -C studio run`. The page opens at 127.0.0.1:8380.
4. Stop the server with Ctrl-C when you are done. A run goes on, and the next start picks it up. Rounds of the director wait
   for your press instead.

Never run a bare `uv sync` or `uv run` here: your shell points uv at a work mirror.

## Make a first cut

1. Press "new…" in the rail, or the name "Reveal studio".
2. Press one of the five tasks.
3. Choose your photos in the Mac's file dialog, which a button opens. A list offers the fixture pairs too.
4. Press "make a first cut". "only open it" makes the job and runs nothing.

The bar over the picture shows each step with its reason. A clip stands on the picture after 6 to 23 s in the test runs, a 480 px draft in every
task but the before and after. "stop" ends it at any step. Your photos are read where they are and never changed. The file dialog was tested
with a stand-in only: no hand has used the real one yet.

| Task | What the first cut does | Where it stops and asks |
|---|---|---|
| Line up a before and an after | the strict match, the loose one after a refusal, then the clip at full size | a weak fit, or a fit that rests on one part of the picture |
| Make a loop (a folder of 2 to 10 JPGs) | lines the stills up, picks a plan, renders | a still that no fit held |
| Turn one photo into another | reads the relation at 1920 px, picks a technique, renders | two photos that share no geometry: mark them, or let the director plan it |
| Direct a planned clip | takes the pair's plan, or makes one from your marks | two photos of your own without marks |
| Join photos and clips | makes a transition between neighbours, joins everything | a file it cannot read |

- **The technique is named** with the numbers that called for it and how you graded clips made that way: in the bar, and on the right once
  there is a clip. The small buttons beside it are other techniques. A press on one makes a draft, asks for the
  marks it needs, or opens a job of that kind with the same photos and marks.
- **A HEIC photo** works in a transition and in a sequence; its name shows in place of a small picture. The loop takes JPGs only.
- **A before and after has three matches**: strict for the same scene, loose for photos that only resemble each other, and the surface fit
  for a subject painted over. For that one, press "draw the outline…", then "fit on its surface", then "fill in the frame…". The part
  Before never showed is made up, and the page marks it.

## The editor

A job opens here. The picture is on top, the timeline under it, and the settings stand on the right.

1. Press a bar on the timeline. Its own settings open on the right. Esc goes back to the whole clip.
2. Drag the end of a bar, or type a number. The change waits in the list on the right, and a reload keeps it. "discard" drops them all.
3. Look at the preview. With "live" on, it renders by itself in 3 to 10 s and stands beside the clip before it.
4. Press "render a 480 draft", or "render full". The render takes every waiting change.
5. Press "keep this one" for the clip you like.

- **"live" shows** a new draft of a transition, the changed leg of a loop alone, or two frames of a directed clip. A before and after has
  no preview. A sentence says why a change waits for your press, and another when a change moved nothing in the picture.
- **A dim setting** cannot act on this clip, and its reason stands beside it. Only a transition's settings can say so yet.
- **In a loop** you add, split, copy, move and remove bars. Press the line in a chosen leg twice for a point that sets its pace. A snap, a
  cut, a morph and slices take no such points.
- **The row under the picture** holds the takes: each clip with its picture and what changed since the one before. A star marks the one you
  kept. A dashed frame is a preview; it leaves when a newer one comes, unless you keep it.
- **An older take** on the picture has settings of its own. The bar says so, and "go on from this clip" brings them back.
- **A leg from a still to itself** shows nothing, so the timeline refuses the step that would leave one.

After a full render the bar offers the file: press "download the clip". A full render does not wait for a grade.

## The director

The tab "director" asks Claude about the clip on the picture. Each look costs money.

1. Write what you want in your words. The field may stay empty.
2. Choose the most one look may cost: $0.50 to $3.00, with $1.00 at first.
3. Press "direct it". The tab shows what Claude does, then its verdict and its cards.
4. Press "apply and render a draft" on a card, "apply only", or "dismiss".

- **A card** names the fault, its frames, the old value and the new one. The studio checks each value and says when one cannot be set. A
  measure on the clip can make a card too, without Claude.
- **"let it improve the clip by itself"** goes round: a look, a card applied, a draft, a look. It stops when Claude calls the clip
  ready, has nothing left, or reaches your number of looks (1 to 4, the first look among them). Every draft stays.
- **The two caps multiply**: 2 looks at $1.00 are $2.00 at most. The answer that crosses a cap is still paid, so a look can cost a little
  more. Four real runs cost $0.49 to $0.82 each.
- **A restart pauses the rounds.** The bar then says how many looks are left. "go on" makes them, and "end them here" does not. Nothing is
  paid before your press.
- **"let the director plan it"** makes the first plan of a clip and costs the same. Every button that starts Claude names its price.
- **The most** the studio lets through is 5 looks after one press and $5.00 a look.
- **Without a `claude` program** press "send the request" in the tab, then say "answer the studio's requests" in a Claude session.

Each look sends to Anthropic, through your Claude account: the clip's frames, copies of the job's photos at 1,600 px, the pictures of your
marks, and the request. The request holds the settings, the plan and what the studio measured.

## Paint marks

1. Press "paint marks" at the top.
2. Choose a colour.
3. Paint over the thing. The studio finds its region in about a second.
4. Paint what it becomes on the other photo, in the same colour.
5. Choose the mark's meaning on the right: becomes, stays in front, must not move, only this changes, the subject, do not cut, look here.
6. Press "use the marks", or "make a directed clip from these marks" when the two photos share no geometry.

- **The tools**: brush, "not this", click, box, outline, "whole photo", eraser. "it takes" says what a stroke means: the thing, what is
  near the stroke, or only the paint.
- **The region can be wrong.** It took a whole building for a cabinet, and a wall without its corners. When it is far more than you painted,
  the page asks: press "near the stroke" or "it is right". "not this" cuts near its own stroke; the outline is the sure way.
- **A HEIC photo takes marks** a few seconds after you open the tools. No RAW photo was tried.
- **A directed clip needs** photo A marked whole with its place outlined on photo B, or a light on both photos. Two people marked alone
  give no plan, and neither does a sun that becomes a far smaller light; then only the director can plan it.
- **A clip made from marks has no generated still.** For about 30 frames two pictures lie over each other in the pane. Making the still is
  not built.

## Join photos and clips

This task is new, and you have not judged it yet.

1. Choose two or more photos and clips. The arrows put them in order.
2. Press "make a first cut". Each transition is made in a job of its own.
3. Drag a clip's ends to trim it, and a photo's end to hold it longer.
4. Press the bar between two items to set its length, for "a plain cut here", or for "edit this transition".
5. Press "render full".

The joined clip takes the size and the rate of the first clip, 1920 px at most. It has no sound, and an HDR clip can look flat. A transition
is made from two still frames, so the motion of the clips stops at both of its ends. A trim drops the marks of a directed transition. No clip
from a phone and no RAW photo was tried here yet.

## The list of jobs, and the earlier screens

The list of jobs shows the clips you kept, then the five newest scenes; "older scenes" opens the rest. "put away" takes a job out of the
list and deletes nothing. "show the jobs put away" has "bring back" on each.

The buttons at the top switch the view. "strip" holds every earlier panel: the measures, each run's log and command, the review page and your
grades, and every request with its answer. "pictures" makes its tiles large, and "graph" draws the job as a graph.

## Keys

`?` shows the whole list on the page.

| Key | Does |
|---|---|
| Space · Left, Right | plays or pauses · one frame; with Shift, ten |
| Up, Down · `[` `]` · Delete | from bar to bar · the chosen bar one frame shorter or longer · takes the chosen bar, point or mark away |
| Cmd-Z, Shift-Cmd-Z | takes your last change back, and brings it again |
| Tab from a chosen leg · the arrows · Delete | goes to the points of its pace · moves a point · takes it away |
| `m` · `a` | notes a fault at the frame · shows the other side in A/B |
| `B` `N` `V` `E` · `1` to `8` · `[` `]` | while you paint: brush, not this, click, eraser · the colours · the brush's width |

Hover a control for its hint. Press its "?" or hold Option for the key behind it.

## Where the files are

A job lives in `benchmarks/runs/<date>/studio/<job>/`. Full renders stand in `<name>/<render>/`, a directed clip's in `run/`, a before and
after's fits in `align/<match>/`. `drafts/` holds the drafts and the five newest previews, `plans/` the plans, `marks/` your marks, `picks/` what you kept.
