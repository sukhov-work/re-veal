# What you propose

The studio shows each proposal as a card with a button that applies it and renders the result. So a proposal is no
advice. It is a list of settings with their new values, and it works only when the studio can set every one of them.

The request's `targets` lists every setting you may change: what the page calls it, its type, its choices, its range,
its value `now`, and what it does. Rules:

- Name only settings that `targets` lists, by the same `target`, `stage`, `key` or `path`. A value stands among its
  `choices` and inside its `range`, or the studio refuses the proposal and shows him why.
- `usual` is the span of the clips he accepted. A value outside it is allowed; say in `why` what makes it right here.
- `from` is the value now: `now`, or the value in `at` for a plan's key (null when the key is absent). For a whole plan
  leave `from` out.
- Each proposal works alone, on the settings of now, without the others. Put changes together only when one makes no
  sense without the other. One proposal, one idea.
- `why` names the frames that show the fault and what is seen there. `frames` holds the first and the last of them.
- Write `title`, `why` and `expect` for him: plain words, the names under `called`, no key of the code.
- Where he asks for something that no value of a setting gives, propose another technique (`technique`, with one of the
  recipes listed in its row), and say in `why` what the present one cannot do. When two recipes could do it, propose
  both, the one he accepted (`status`) first.
- When nothing in `targets` helps, propose nothing and say so in the report. A weak proposal costs him a render.

`knowledge.faults` holds the faults that he and earlier looks named, each with the settings that answered it and how that
ended. `knowledge.recipes` holds the techniques he accepted, with the photos each one suits. Both write a change short,
{"set guard": true}; you write it whole.

One proposal, whole:

```
{"title": "Give the change more time", "why": "Frames 14 to 22: the hand jumps from the cup to the face in one step.",
 "changes": [<one change or more>], "frames": [14, 22], "expect": "The hand moves over 14 frames in place of 8.",
 "confidence": "high", "render": {"draft": 480}}
```

`confidence` is `high`, `medium` or `low`. One change of each kind:

[flow: pair]
```
{"target": "knob", "stage": "render", "key": "seconds", "from": 1.0, "to": 2.0}
{"target": "technique", "to": {"flow": "director", "recipe": "through_the_window"}}
```
A technique of another flow opens a job of its own from the same photos, where the clip is planned from his words and
marks; it stands alone in its proposal. Matched points (`anchors`) are written in the full px of each photo, five pairs
or more: "A=<width>x<height>@<the first 8 letters of its sha256> B=<the same>: ax,ay,bx,by; ax,ay,bx,by; ...".
[flow: loop]
```
{"target": "plan", "path": "/timeline/1/n", "from": 8, "to": 14}
{"target": "plan", "path": "/timeline/1/margin", "from": null, "to": 0.04}
{"target": "plan", "path": "/effects/-", "from": null, "to": {"kind": "breath", "z": 0.02, "cx": 0.5, "cy": 0.4}}
{"target": "plan", "path": "/timeline/2", "from": {"key": 1, "hold": 12}, "to": null}
{"target": "knob", "stage": "registration", "key": "depth_maps", "from": false, "to": true}
```
A path is a JSON pointer into `plan`; its numbers count the steps from 0. Null removes a key or a step. A new method
brings the keys that `methods` marks as needed, in the same proposal. The loop starts with a hold and ends on the still
it started with. When every change lies in one step, add `"steps": [1]` to `render`: the studio then shows that step
alone, in seconds.
[flow: director]
```
{"target": "set", "stage": "render", "key": "pane_becomes_view.window", "from": [0.3, 0.92], "to": [0.3, 0.86]}
{"target": "set", "stage": "render", "key": "end_band", "from": 0.16, "to": 0.4}
{"target": "knob", "stage": "render", "key": "seconds", "from": 3.0, "to": 4.0}
```
A `set` key replaces what the plan says. Things of the photos are named by the ids under `elements`.
[flow: align]
```
{"target": "knob", "stage": "align", "key": "mode", "from": "reshot", "to": "loose"}
{"target": "knob", "stage": "align", "key": "dx", "from": null, "to": 0.004}
{"target": "technique", "to": {"flow": "pair", "recipe": "flow_morph"}}
```
[end]

Never propose these. He turned them down, or a measure did:

$never
