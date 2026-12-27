"""The hints of the director's proposals and of its presses (2026-12-27), merged into registry/hints.HINTS. The second
look's own rows (`control.look_ask`, `region.look` and the like) stand in hints_shell.py.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import H

HINTS: dict[str, dict[str, Any]] = {
    "control.look_brief": H(
        "What you want of the clip, in your words: a fault to repair, or what should happen in it. Claude answers them first. The field may stay empty."
    ),
    # the presses under your words
    "control.look_direct": H(
        "Claude looks at the clip on screen, a draft too. It gives a verdict and says which settings to change. The run ends when it has cost the amount on the button."
    ),
    "control.look_send": H(
        "Claude cannot start from here, so this writes your words and the clip's name into a request. A Claude session answers it when you say “answer the studio's requests” there."
    ),
    "control.look_plan": H(
        "There is no clip yet, so Claude looks at your photos, your words and your marks and plans the clip. You see the plan before anything is rendered."
    ),
    "control.look_again_plan": H(
        "Claude plans the clip from your photos, your words and your marks, as if there were none yet. The clips you have stay."
    ),
    "control.look_improve": H(
        "Claude applies its first proposal, renders a 480 px draft and looks at it, again and again. It stops when it calls the clip ready, has nothing to propose, or reaches the number of looks. Every draft stays."
    ),
    "control.look_usd": H(
        "The most one look may cost, counted at the API's list price. A look that reaches it stops and may give no verdict."
    ),
    "control.look_looks": H("How many times Claude may look at the clip in one press, the first look among them."),
    # the rounds after a restart (runner/chain.py `paused`)
    "control.chain_resume": H(
        "The studio stopped while the rounds ran. Nothing runs and nothing is paid until you press here; then the looks that are left are made."
    ),
    "control.chain_end": H("Ends the rounds as they stand. Every draft they made stays."),
    # a proposal
    "region.proposals": H(
        "What Claude or a measure says to change, the most useful first. Each one is checked, and nothing changes until you press."
    ),
    "region.prop_claude": H("Claude wrote this one after it looked at the clip named here."),
    "region.prop_rule": H(
        "A number that the studio measured on the clip named here calls for this one. No Claude run made it."
    ),
    "region.prop_other": H(
        "What Claude or a measure says about another clip of this job. Open that clip to see them beside it."
    ),
    "region.prop_earlier": H("The proposals of earlier looks, and the ones you applied or put away."),
    "control.prop_render": H(
        "Puts these values into your settings and renders a 480 px draft, or the named steps alone. The clip you have stays."
    ),
    "control.prop_apply": H(
        "Puts these values into your settings and renders nothing. They wait with your other changes."
    ),
    "control.prop_dismiss": H("Puts the card away. It stays under the earlier proposals."),
    "control.prop_turn": H(
        "Opens a job of the same photos made in this other way, with your marks, and starts its first clip. This job stays as it is."
    ),
    "control.prop_open_only": H("Opens the job of the same photos made in this other way, and starts nothing there."),
    "control.prop_opened": H("Opens the job this proposal led to."),
    "control.prop_frames": H("Shows the clip it speaks of, at the first of these frames."),
    "chip.prop_applied": H("Its values are in your settings, or in a clip that was made with them."),
    "chip.prop_refused": H(
        "The studio checked the values and one of them cannot be set. The reason stands on the card."
    ),
    "chip.prop_stale": H("A setting it starts from has another value now, so it no longer fits."),
    "chip.prop_dismissed": H("You put this one away."),
}
