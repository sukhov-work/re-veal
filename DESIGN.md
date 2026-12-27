---
name: Reveal studio
description: One dark light-table for aligning, transitioning and looping the owner's photographs, every stage shown as a strip of frames
colors:
  ground: "#141618"
  panel: "#1c1f22"
  panel-raised: "#24282c"
  line: "#30353a"
  line-strong: "#454b52"
  text: "#e8e8e6"
  text-muted: "#9aa1a8"
  text-faint: "#8a9198"
  amber: "#e0a65a"
  amber-deep: "#c78a3b"
  amber-ink: "#1a1200"
  ok: "#5cc48a"
  running: "#e0a65a"
  failed: "#e8706a"
  info: "#6aa9f0"
  generated: "#b48ef0"
  photo-a: "#6aa9f0"
  photo-b: "#f0a06a"
typography:
  title:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "0em"
  heading:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0em"
  body:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: "0em"
  label:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: "0.01em"
  data:
    fontFamily: "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: "0em"
rounded:
  sm: "3px"
  md: "6px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.amber}"
    textColor: "{colors.amber-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "6px 14px"
  button-primary-hover:
    backgroundColor: "{colors.amber-deep}"
  button-secondary:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.text}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "6px 14px"
  chip-state:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.text-muted}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "1px 6px"
  input:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.text}"
    typography: "{typography.data}"
    rounded: "{rounded.sm}"
    padding: "4px 8px"
  frame-tile:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.text-muted}"
    typography: "{typography.data}"
    rounded: "{rounded.sm}"
    padding: "0px"
---

# Design System: Reveal studio

<!-- Written 2026-11-04 by the Claude Code session as the committed visual world for the UI rebuild; amended the same day after the comp build (`research/2026-11-04/comp_build.md`: the strip's height, the faint and failed colours' contrast, the selected-and-generated rule) and its critique (`comp_critique.md`: the viewer's hierarchy, the tick floor, the focus ring on the thumb) (the "replace" path of impeccable's new-work: the incumbent pages are evidence, not the system). The build session applies it; the owner's eye on the first screens may amend it (a dated note here). Amended 2026-12-26 after the restructure he ordered ("Restructure inside the light table (Recommended)"; `research/2026-12-26/c_page_build.md`, `c_align_panels.md`): Layout, the stage strip, Buttons, Navigation, Inputs, the viewer, and four new components (the start screen, the next bar, the Judge panel, the drawing tool). No token in the frontmatter changed: the built sheets use the same values. Amended again that evening after the critique of the rebuilt page and its fix round (`c_critique_final.md`, `c_studio_fixes.md`): the bar on a narrow window, hints, refused fields, a changed setting, the "?" and the plan's bars. Amended 2026-12-27 after the editor build (commit a337c86; reports `e_*.md` in `research/2026-12-27/agents/`): the eight mark colours, the amber on a proposal, eight components from "The editor" on, and three rules from that evening's critique. No token in the frontmatter changed: `studio.css` is as it was, and the new sheets use its values. The fix round of the same evening changes parts of it; the entries say which. -->

## Overview

**Creative North Star: "The light table"**

The studio is where one photographer judges his own pictures and the clips made from them, so the surface is a dark, colour-neutral light table: the photographs and the rendered frames are the only saturated things on screen, and every control sits in quiet greys around them. The one brand colour is the amber of the Reveal wordmark, used for the primary action, the current selection and anything "running"; green, red and blue carry states and the two photographs' identities and nothing else.

The density is that of an editing tool, not a website: tables of numbers, a strip of frames across the top, knobs with their ranges, measures with axes. Everything is a standard web control the owner already knows (buttons, inputs, selects, tabs, tables with sortable headers, a range slider); the world lends only its type, palette, density and one signature move.

The signature move: **every process is a strip of frames.** The pipeline of a job reads left to right as a contact sheet, one frame per stage (its thumbnail, its name, its wall time, its state chip), and each stage opens into its own panel beneath the strip. A render is a strip of its frames with the generated ones marked; a candidate page is a strip of candidates. Nothing in the studio is a step the owner cannot see as a picture.

**Key Characteristics:**
- Dark neutral surfaces, one amber accent, state colours only where they carry meaning.
- One sans family for the interface; a monospace only for numbers, hashes, paths and plan keys.
- Strips of frames as the structure of every process; tables for every measure; no cards.
- Flat regions separated by 1 px lines; depth only on overlays that must float.
- Motion only as state feedback, 150–200 ms, no entrances.

## Colors

A neutral grey ramp that does not tint the photographs, one warm accent, and five meanings.

### Primary
- **Amber** (#e0a65a): the primary action (render, save, open), the current selection in a strip or a list, the "running" state, the focus ring. On at most a tenth of any screen.
- **Amber deep** (#c78a3b): the amber control's hover and active face.

### Neutral
- **Ground** (#141618): the page.
- **Panel** (#1c1f22): the rail, the inspector, a stage's panel.
- **Panel raised** (#24282c): a control's resting face, a chip, a table header row, a hovered row.
- **Line** (#30353a) and **Line strong** (#454b52): separators and borders; the strong one on focused or selected regions and table outlines.
- **Text** (#e8e8e6), **Text muted** (#9aa1a8), **Text faint** (#8a9198): primary copy; labels, units and secondary cells; placeholder text (4.65:1 on the raised face; the earlier #6c737a measured 3.09:1 there and is kept only for disabled text at 40 % opacity).

### Meaning colours
- **OK** (#5cc48a): a task done, a measure within its bar, READY.
- **Running** (the amber): a task running or queued.
- **Failed** (#e8706a): a task failed, a refusal, NOT READY, a measure past its bar, a marked fault frame (4.92:1 on the raised face; #e5655a measured 4.48:1 there).
- **Info** (#6aa9f0): a note, a link, an UNVERIFIED tag.
- **Generated** (#b48ef0): any frame or pixel a model produced (RIFE in-betweens, a keyframe): the badge, the tick on a strip, the outline of the frame.
- **Photo A** (#6aa9f0) and **Photo B** (#f0a06a): the two photographs' identities in overlays, the blend slider's ends, the timeline's ends.
- **Overlay magenta** (#ff00ff, since 2026-11-05; not a token above): a mask laid over a photograph, and nothing else. It marks a matte in the director flow. In the align flow (2026-12-26) it marks the changed area and the part of Before that an export filled in; that second mask lies on Before's side of the wipe alone. That part is made by a script, not by a model, so it is not violet.
- The points of a fit are drawn in photo A's blue, with a dark edge (2026-12-26).
- **Mark colours** (since 2026-12-27; not tokens above; the page gets them from `registry/marks.py`): red #ff4d4d, blue #3d8bff, green #2fd06a, yellow #ffe34d, violet #9a6bff, cyan #2fe0e0, pink #ff6ad0, white #f4f4f2. One colour is one thing he marks, and up to eight things must be told apart on a photo. The tokens cannot do that, because each of them already means a state or one of the two photos. The mark colours lie on the photos and on their swatches and nowhere else. Every region and every swatch also carries its number.
- Open since 2026-11-05 (backlog row T102): Info and Photo A share #6aa9f0, so an "unjudged" chip and a "draft 480" chip wear k0's blue; the owner decides which of the two changes.

### Named Rules
**The Neutral Ground Rule.** Nothing behind or beside a photograph is tinted: the greys are neutral to 2 units of chroma. A photograph's colour is judged against grey.
**The One Amber Rule.** Amber marks the action, the selection and the running task. It never decorates; a heading, a border or an icon is never amber. On a photograph it marks one thing, the shape being drawn (2026-12-26). A saved shape is drawn in the text colour over a dark edge, so it reads on any photo. A changed setting is no longer amber: its name turns bold in the text colour, with a small square before it (the fix round of 2026-12-26). In the editor the playhead and the chosen bar are amber, as a selection is. While the director's tab holds the amber button, the next bar's own is drawn plain (2026-12-27).
**The Generated Violet Rule.** Every model-made pixel on screen carries the violet mark where it is shown; a strip, a scrubber and a sheet all mark it the same way.

## Typography

**Display Font:** none; the interface has no display voice.
**Body Font:** the system sans (system-ui, SF Pro on the Mac)
**Label/Mono Font:** the system monospace (ui-monospace, SF Mono) for numbers, md5s, paths, plan keys and log lines

**Character:** quiet and exact; the type never competes with a photograph. Hierarchy comes from weight and size steps at a 1.14 ratio, not from a second family.

### Hierarchy
- **Title** (600, 1.25rem, 1.25): the job's name at the top of the work area; one per screen.
- **Heading** (600, 1rem, 1.3): a stage's or a panel's name.
- **Body** (400, 0.875rem, 1.45): notes, the skeptic's text, help lines; 65–75ch measure in prose panels.
- **Label** (500, 0.75rem, 1.3, 0.01em): control labels, chips, table headers, the frame numbers under a strip; also the floor for axis ticks and tags (12 px; the comp's 11 px ticks were off the scale). The "?" keeps to it since 2026-12-26: a 12 px glyph with 24 px or more around it to press.
- **Data** (mono 400, 0.8125rem, 1.4): every number, hash, path and key; tabular numerals on; right-aligned in tables.

### Named Rules
**The Data Mono Rule.** Monospace carries data, never prose. A sentence is set in the sans even inside a table.
**The Units Rule.** Every number shows its unit or its frame index beside it in the muted colour ("4.1 px", "f 25", "63 s").

## Layout

A fixed three-region shell on a 27-inch display, 1440 px and wider: a 240 px left rail, the work area, and a 320 px right inspector. Since 2026-12-26 the work area holds, from the top, the job's head, the stage strip as one 44 px row in groups, the next bar, and the stage's panel, which starts at y 173 at every window size. With the large strip chosen the panel starts at y 353. The inspector's column closes when it has nothing to show, and the panel takes its width. The next bar stays in the window while the panel scrolls under it. Under 1200 px the bar takes two lines, so its sentence is read whole beside four buttons. With no job open the start screen takes the work area. At 1280 px and below the inspector sits under the panel; a "settings" button in the stage's head goes to it and, on an export, prints the chosen frame and shape. At that size the next bar leaves the window once you scroll down to the inspector. The rail keeps its 240 px at every width; the collapse to icons below 1100 px, in this file since 2026-11-04, was never built. The spacing unit is 8 px: 4 inside controls, 8 between related controls, 16 between groups, 24 between regions, 40 around the work area. Tables run at 13 px with 4 px cell padding and may exceed 120ch. A selected tile or frame has a 2 px amber outline. Since 2026-12-27 a job opens in the editor, which has columns of its own (Components, "The editor"); the sizes above are the strip view's.

## Elevation & Depth

Tonal layering, no shadows at rest: the ground, the panel and the raised face are three greys, and regions are separated by 1 px lines. A shadow appears only on an overlay that must float over a photograph (a popover, a dropdown, a dragged timeline bar): `box-shadow: 0 8px 24px rgba(0,0,0,0.45)`, with an offset and a soft blur.

### Named Rules
**The Flat-By-Default Rule.** Surfaces are flat; a line, not a shadow, separates them. Depth is reserved for things that are literally above the page.

## Shapes

Right angles softened to 3 px on controls and 6 px on floating overlays; 1 px borders in the line colour; frames and photographs are never rounded or clipped; thumbnails keep their aspect inside a fixed-height tile with a ground-coloured letterbox. No pill shapes, no circles standing in for a status (a chip with a word carries a state).

## Components

### Buttons
- **Shape:** 3 px radius, 1 px border in the line colour on the secondary face.
- **Primary:** amber face, amber-ink text, label type, 6 × 14 px padding. One amber button a screen (2026-12-26), and it stands in the next bar; on the start screen it stands in the open form. A panel keeps a plain button for the same action.
- **Hover / Focus:** the deep amber face; a 2 px amber focus ring offset 2 px; 150 ms background transition.
- **Secondary:** the raised panel face with light text; **Ghost:** no face, muted text, for cancel, "show" and "go on".
- **Disabled:** 40 % opacity, no hover; **Loading:** the label replaced by "working…" and the button inert, never a spinner beside it.

### Chips (state)
- **Style:** the raised face, label type, 1 × 6 px padding, 3 px radius; the text in the meaning colour (OK, running, failed, info, generated), the face unchanged.
- **State:** a chip names a state in a word (done, running, failed, lost, draft, generated, READY, NOT READY); it is never only a colour.

### Containers
- **Corner Style:** none for regions; 3 px for a stage panel's inner boxes only where a border is needed.
- **Background:** the panel grey; a raised face only for controls and table headers.
- **Shadow Strategy:** none (see Elevation).
- **Border:** 1 px lines between regions; never a card inside a card.
- **Internal Padding:** 16 px; 8 px in dense tables.

### Inputs / Fields
- **Style:** the ground colour inside a 1 px line border, 3 px radius, data type, 4 × 8 px padding; a unit label to the right in the muted colour. A closed set is a list, and a stated range gets a slider beside its number (both built 2026-12-26). A field for a plan or a box takes the full width, and its title holds the whole value.
- **Focus:** the border turns amber; no glow.
- **Error / Disabled:** a failed-colour border and a message beneath naming the problem and the fix; disabled at 40 % opacity. Built for the start forms and the settings on 2026-12-26: a refusal names its field, which takes the border, the sentence and the focus.

### Hints
The popover's title is the control's own words, in the body type. What it does stands under it, with the default and the range. The key, the stage that reads it and its source are for a session: they show on a press of the "?" or while Option is held (2026-12-26). A stage's own text for a programmer opens from its "?", not from the panel.

### Navigation
- The rail, from the top (2026-12-26): "new…", what runs with its elapsed seconds, what waits for Claude, the jobs grouped by scene with a filter field, then the models in one line that opens and the list of keys. The two middle lists vanish when they are empty. A job's row says in one phrase where the job stands. The current job's row has the amber selection bar on its left edge at 2 px (the one place a coloured edge is allowed, and only at 2 px). Keyboard: the list is one Tab stop; up and down move the selection, Enter opens.

### The stage strip (signature)
One tile per stage of the job's pipeline, left to right, in two sizes since 2026-12-26.
- **Compact** (the default): 44 px high, a 34 px thumbnail, the name, the state in a word. The tiles stand in labelled groups (Prepare, Make, Judge; the align flow has Prepare, Compare, Save). An optional stage is a segment of its parent's tile. An empty tile shows its name once. The detail and the wall time are in the tile's hint and the panel's head.
- **Large**, behind "pictures" in the job's head: the 96 px thumbnail, the name in label type, a detail line, the wall time and the state chip beneath; an optional stage is a short tile under its parent.

Both follow the same rules. The selected stage has the amber outline; a failed stage the failed outline; a stage with generated content the violet tick. A frame that is both selected and generated carries the violet outline inside the frame and the amber ring outside it (the comp's rule, kept). Clicking a tile opens the stage's panel; "rerun from here" lives in the graph, and a plain rerun in the next bar. The same component shows a render's frames (every frame or every Nth, generated frames outlined violet) and a round's candidates.

### The start screen (2026-12-26)
Four tiles in one row, one per task, in the strip's own style and never as cards. A tile shows a frame of the last clip of its kind, the task as a sentence ("Line up a before and an after"), and what the task takes. A press opens the task's form under the row, with the paths used before as ghost buttons. Below stands a table, one row per scene, newest first: a thumbnail, the name, the kind, the date, where it stands (gone since the fix round of 2026-12-27: the rail holds the one list of jobs). Older jobs of a scene open from a button in its row. A line under the forms says what this browser keeps, with "forget these" beside it. A browser that has opened a job before starts on that job, not here. Since 2026-12-27 a form takes its photos from the system's file dialog and shows each one 72 px high (two or more: 48 px). "make a first cut" is its amber button, and "only open it" the plain one.

**The list of jobs in the rail** (the fix round of 2026-12-27). The scenes with a kept clip come first, then the five newest, then the others behind one line, "older scenes". A row has a picture, the name and where it stands. "put away" shows on the row, and "show the jobs put away" under the list turns it over.

### The next bar (2026-12-26)
One panel-grey line under the strip with a 1 px strong border, on every stage. On the left the next step as a sentence and under it the reason, in the muted colour. On the right the amber button and the plain ones beside it. A failure or a missed bar turns the border to the failed colour. Once a job has a clip the bar is 48 px high at every step (since the fix round of 2026-12-27). A reason wider than its line runs on over the bar's two lines (since that night). Where the lines are too short the clip's name gives its place to a "…", and where that is not enough "… more" ends the second line. Both open the whole under the bar, as a layer with the bar's own border over the page, so the picture keeps its place. While a stage runs, a 2 px amber progress line lies on the bar's lower edge, and the bar speaks to a screen reader. The page speaks to its reader as "you", and every state is a word ("not yet", "out of date", "still 1 not lined up").

### The Judge panel (2026-12-26)
The second look, the review page and the grades in one panel. The clip or the built page stands on the left; on the right the three parts, one open and the others a line each, scroll in their own column (380 to 520 px). The clip never leaves the window while he writes about it. A form filled from an earlier round says so and saves nothing until it is touched. "leave it ungraded" asks once.

### Measure plots
SVG line plots with axes, a baseline, the bar as a dashed line, markers for the frames the skeptic named; the step series, the seam, an object's stability per frame. Never a sparkline without axes.

### The viewer and the scrubber
One large frame under judgement fills the space between the strip and the axis (sized from the window); A and B are small beside it or the two ends of the wipe; the active comparator mode is drawn pressed; play and pause at 25 fps sit beside the scrubber. The scrubber is a range input over the render's frames, keyboard-steppable (left and right by one frame, shift by ten), the frame index and its t in data type, the plots beneath aligned to the same x; its focus ring sits on the thumb, never on the whole track (the comp's 1,832 px amber rectangle was the loudest thing on the screen, the critique of 2026-11-04). Since the fix round of 2026-11-05: the render's name, its modes, the sources A and B and the list of renders sit in a column of 300 to 400 px beside the frame. The frame's height comes from the window with a 240 px floor, so at 1280×800 the frame and its scrubber fit the window (backlog row T105 holds the trade: 17.8 % of the source on screen against 21.2 % below the fold). The violet outline marks the picture at fit and the box at 1:1 and 2×. Since the restructure of 2026-12-26 the loop's frame shows at 56.2 % of its source's height at 2560×1440, 35.2 % at 1440×900 and 29.5 % at 1280×800. In an align job the wipe has After on the left and Before on the right, as Reveal's own slider does.

**Drawing on the picture** (2026-12-26). One shape at a time, a polygon or a box, over the picture at fit, 1:1 and 2×. The shape being drawn is amber, 2 px, with its next edge dashed; a saved outline is a line in the text colour, a box to keep a dashed one. Every line has a dark edge under it and keeps its width at each zoom. Mouse, keyboard and typed corners give the same shape. Save, undo and cancel stand in the next bar. Since the fix round the same tool draws the loop's boxes: what must stay put, what is measured under each fit, and what the measure follows.

### The loop's plan
A bar holds the picture of the still it rests on, 44 px high, and its words. The plan's own keys and the plans of other scenes are folded (2026-12-26).

### The editor (2026-12-27)
A job opens here. Three columns hold the window's height: the rail (240 px, or 48 px when folded), the work area, and the right panel (340 px, 320 px in a window of 1280 px or less). The work area holds the job's head, the next bar, the picture with one line of controls, and the timeline docked under it. The picture takes what the window leaves: 424×530 px for a pair at 1440×900 and 344×430 px at 1280×800 (`e_bw_editor_wiring.md`). Only the right panel scrolls. "strip", "pictures" and "graph" in the job's head open the earlier views.

### The timeline (2026-12-27)
One axis of frames with a row per track; the names stand in a 58 px column that a zoom does not move. The rows are the ruler (20 px), the clips (48 px; 24 px for each lane of a directed clip), the effects (19 px each), the marks (21 px) and the step series (58 px). Since the fix round of that evening the clips' rows grow with the window: 1.3 times from 1,000 px of height and 1.75 times from 1,300 px. The track of the marks reads "faults", and the step series "movement"; a bar of it is red only where a limit was crossed.
- **A bar** has the raised face for a hold and the panel's face for a transition. It holds up to six small stills, its name and its length in frames (since the fix round: up to 14 frames of the clip itself, fetched when they come into view). The violet line inside it says that a model drew its frames, and the 2 px amber ring that it is chosen. Its end shows a grip of two thin lines under the pointer or on the chosen bar, and since the fix round on a transition's end at rest. A bar in the hand floats with the overlay's shadow, and a bubble names the new length.
- **The playhead** is a 1.5 px amber line, and its grip is the thumb of a real range input on the ruler.
- **The points of a leg's pace** lie on a line over its bar: 9 px squares in the text colour, the chosen one amber. The line is grey until the leg is chosen, and it has a dark edge.
- **A mark on a frame** is a 9×12 px tag in the failed colour, violet for a generated still, hollow for a painted frame. The step series dims to 40 % while the clip on screen does not hold the latest changes.
- **The camera of a directed clip** has a bar in a row of its own, without a grip (since the fix round).
- **The frames a card names** are shaded over all rows until the next press on the timeline (since the fix round).
- The sequence flow (commit f6071fc) adds a plain cut: a dashed 16 px mark over the line between two items.

### The takes (2026-12-27)
A list over the picture names every clip of the job, the newest first, with the previews in a group of their own. "keep this one" stands beside it. That was commit a337c86.

Since the fix round of that evening a row of takes, 48 px high, stands under the picture in its place. A take is a 42 px picture with two lines beside it: what changed since the take before ("The clip's length 5.5 → 1.4"), and its kind and length. The one on the picture has the amber ring, a kept one a star, and a preview a dashed frame. One preview stands there at most.

### The right panel (2026-12-27)
Two tabs in one segmented control: "properties", and "director" with the count of open proposals. The first shows the settings of the chosen bar, or those of the whole clip. A setting with a known range is a slider beside its field. A word next to its name says what it acts on ("this leg", "the box on the picture"), and since the fix round only where that is less than the whole clip. Since that round the name stands in plain words over its control, and the script's key shows in the hint and while Option is held. A setting that cannot act is dim, with its reason in that word's place. The folds stand open where the panel has room. A setting under the focus lights its bar and draws its box on the picture. A changed value keeps "was 8" and "reset" beside it. The unsaved changes stand in one list at the top, with "discard".

### The live switch (2026-12-27)
A checkbox, "live", stands over the settings, with one sentence that says what is shown or why a change waits. The preview opens beside the earlier clip in the comparator. A line over the picture names the change ("seconds 2 → 4.5") with "before" and "now", and a chip on the picture says "changed since this render". Since the fix round of that evening the line and every message lie over the picture, so its box stays equal to the pixel. A new clip plays once by itself and then rests.

### A proposal (2026-12-27)
The reports call it a card; it is a flat block under a 1 px line, with no face, border or shadow of its own, so the rule against cards holds. It has a title, the reason, and one row per change: the setting in words on the left, the old and the new value in data type on the right. Its frames are a link that moves the playhead. The first open proposal holds the screen's amber button; "apply only" and "dismiss" are plain. A refused one has a muted title and its reason in the failed colour.

### The marking bar (2026-12-27)
"paint marks" in the job's head puts the whole photos in the picture's place. One line over them holds the tools as a segmented control (brush, "not this", click, box, outline, whole photo, eraser), eight 24 px swatches with their numbers, the way a stroke is read, and the brush's width. The answer to a stroke has a line of fixed height, so no picture moves when it speaks. Since the fix round a region ten times its stroke asks there, with "near the stroke" and "it is right", and the amber button waits for one of the two. A region is a 2 px line in its colour over a dark edge, with the colour inside at 32 %. The right panel has one row per thing, and the next bar holds the amber button.

### A chain's steps (2026-12-27)
While a chain runs, its steps stand under the next bar's sentence, one line each with the step's name and its note. After a first cut one line under the bar names the recipe with its numbers, and the other recipes follow as small plain buttons. Since the fix round of that evening that line stands at the top of the right panel once the job has a clip. A stop writes its whole sentence over the full width, with the ways on as buttons under it.

## Do's and Don'ts

### Do:
- **Do** set every number in the monospace with its unit, right-aligned in tables (tabular numerals).
- **Do** mark every generated frame with the violet outline wherever it appears.
- **Do** keep the ground and panels neutral grey; judge photographs against grey.
- **Do** use one primary amber control per screen and standard web controls everywhere.
- **Do** theme the browser's own surfaces: the focus ring amber, the selection highlight amber at 30 %, the scrollbar thin in the line colour, the caret amber.
- **Do** give one thing one name: on the setting, in the bar and in the list of changes. A script's key stands in the hint (2026-12-27).
- **Do** dim a setting that cannot act on the present clip, and print the reason where it says what it acts on (2026-12-27).

### Don't:
- **Don't** nest cards, add a kicker above a heading, or number sections.
- **Don't** use a second type family, a display face, gradient text or an icon tile above a heading.
- **Don't** animate an entrance; the page loads into the task (Reveal's current fade-in is dropped).
- **Don't** use colour as the only carrier of a state; the chip's word carries it.
- **Don't** put a sparkline, a progress ring or a rounded placeholder where content belongs; a measure gets axes, a pending stage gets its name on the grey tile.
- **Don't** let the picture move or change its size while a result loads or a message comes and goes (2026-12-27).

The three rules of 2026-12-27 come from that evening's critique (`e_critique.md`, P1 findings 6 and 7, P2 findings 9 and 19). The page of commit a337c86 breaks all three: one move of a slider shifted the picture by 42 px three times. The fix round of that evening keeps all three, with one limit: only a transition's settings know when they cannot act (`e_fx_b_editor.md`; backlog T196).
