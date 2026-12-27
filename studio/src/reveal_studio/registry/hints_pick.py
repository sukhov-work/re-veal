"""The file dialog's sentences (2026-12-27; backlog T179), merged into registry/hints.HINTS.

`control.pick…` are the page's own buttons and the one typed field; `prompt.…` is what the system's dialog says above its
list, chosen by the page through `prompt_key`; `pick.…` is what the page shows when no path came back. The server reads the
last two from here (server/pick.py), so the prose test covers them with every other sentence.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import H

HINTS: dict[str, dict[str, Any]] = {
    # the page's controls
    "control.pick": H(
        "Opens this Mac's file dialog in front of the browser, in the folder you last picked from. What you choose stays where it is; the studio keeps its path."
    ),
    "control.pick_change": H(
        "Opens the file dialog again. The one shown here stays until you choose another; cancel leaves it as it is."
    ),
    "control.pick_typed": H(
        "The full path, as /Users/you/Pictures/before.jpg; more than one goes on lines of their own. This field stands here only when the studio finds no file dialog to open."
    ),
    # what the dialog says above its list
    "prompt.photo": H("Choose a photo."),
    "prompt.photos": H("Choose the photos. Hold Command or Shift to take more than one."),
    "prompt.before": H("Choose the before photo."),
    "prompt.after": H("Choose the after photo."),
    "prompt.photo_a": H("Choose photo A, the start."),
    "prompt.photo_b": H("Choose photo B, the finish."),
    "prompt.folder": H("Choose a folder."),
    "prompt.photo_folder": H("Choose the folder that holds the photos (JPG)."),
    "prompt.run_folder": H("Choose an older run folder, under benchmarks/runs."),
    "prompt.clip": H("Choose a clip."),
    "prompt.photo_or_clip": H("Choose a photo or a clip."),
    "prompt.sequence": H("Choose the photos and clips of the sequence. Hold Command or Shift to take more than one."),
    # what the page shows when no path came back
    "pick.open": H("A file dialog is already open. Choose there or cancel it, then press again."),
    "pick.left_open": H("The file dialog stood open for 10 minutes, so the studio closed it. Press again to choose."),
    "pick.failed": H("The file dialog did not open. Press again; the studio's log holds the reason."),
    "pick.no_program": H("The studio finds no file dialog to open on this computer. Type the full path here."),
}
