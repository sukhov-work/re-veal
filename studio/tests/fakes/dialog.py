#!/usr/bin/env python3
"""A stand-in for `osascript` as server/pick.py starts it: `osascript -l JavaScript -e SCRIPT ASK`, ASK one JSON object.
No window opens. A test or a drive names it in REVEAL_STUDIO_DIALOG through an executable that runs this file, and
steers it by the JSON file that FAKE_DIALOG names, read again at every start, so one server can be given another answer
per press:

- `{"paths": [...]}` prints that list, as the real dialog does after "Open"; `[]` is a cancel;
- `"seconds": 3` waits first, as an open dialog does; `"stubborn": true` ignores SIGTERM meanwhile;
- `"says": "text"` prints that text in place of a list; `"dies": "reason"` prints it on stderr and exits with 1.

What it was started with goes to `<that file>.seen`, one JSON line per start: `{"pid", "argv", "ask"}`.
"""

from __future__ import annotations

import json
import os
import signal
import sys
import time
from pathlib import Path


def main() -> int:
    steer = Path(os.environ["FAKE_DIALOG"])
    given = json.loads(steer.read_text())
    if given.get("stubborn"):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    with open(f"{steer}.seen", "a") as f:
        f.write(json.dumps({"pid": os.getpid(), "argv": sys.argv[1:], "ask": json.loads(sys.argv[-1])}) + "\n")
    time.sleep(given.get("seconds", 0))
    if given.get("dies"):
        print(given["dies"], file=sys.stderr)
        return 1
    print(given["says"] if "says" in given else json.dumps(given["paths"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
