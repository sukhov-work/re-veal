"""File helpers every layer shares: digests, JSON read and atomic write, repo-relative paths, log tails, timestamps."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

Json = dict[str, Any]
"""A record as the job folder stores it: job.json, stage.json, round.json, a request, a view."""


def log(msg: str) -> None:
    print(f"studio: {msg}", file=sys.stderr, flush=True)


def now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="milliseconds")


def stamp() -> str:
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def md5_file(p: str | Path) -> str:
    """The md5 of a file: an identity for outputs (never a security check)."""
    h = hashlib.md5(usedforsecurity=False)
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256_file(p: str | Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_json(p: str | Path, default: Any = None) -> Any:
    """The parsed file, or `default` when it is missing or not JSON. A script may write NaN for a measure it could not
    take (loop_seq.py's `dexp_max` of a leg between equal frames): it is read as null, so no view meets one."""
    try:
        return json.loads(Path(p).read_text(), parse_constant=lambda _: None)
    except (OSError, ValueError):
        return default


def finite(obj: Any) -> Any:
    """The same value with null in place of every number that is not finite. Python writes NaN and Infinity into JSON,
    and a browser's parser refuses the whole text for one of them."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: finite(v) for k, v in obj.items()}
    return [finite(v) for v in obj] if isinstance(obj, list | tuple) else obj


def to_json(obj: Any, indent: int | None = None) -> str:
    """JSON that every parser reads."""
    try:
        return json.dumps(obj, indent=indent, allow_nan=False)
    except ValueError:
        return json.dumps(finite(obj), indent=indent, allow_nan=False)


def write_json(p: str | Path, obj: Any) -> None:
    """Writes a file beside `p` and renames it, so a reader never sees half a record. The file's name is new on every
    write: two writers of one record, two threads or two servers, then never rename each other's file away."""
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{p.name}.", suffix=".tmp", dir=p.parent)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(to_json(obj, indent=1))
        os.chmod(tmp, 0o644)  # mkstemp makes a file only its owner reads
        os.replace(tmp, p)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def rel(p: str | Path, root: Path) -> str:
    """A path as the repo-relative string the records carry; a path outside `root` stays as given."""
    p = Path(p)
    try:
        return str(p.resolve().relative_to(root))
    except ValueError:
        return str(p)


def inside(p: str | Path, base: str | Path) -> bool:
    try:
        Path(p).resolve().relative_to(Path(base).resolve())
        return True
    except ValueError:
        return False


def tail_lines(p: str | Path, n: int = 20) -> list[str]:
    """The last `n` lines of the file's last 16 KiB (an empty list when it cannot be read)."""
    try:
        data = Path(p).read_bytes()[-16384:]
    except OSError:
        return []
    lines = data.decode("utf-8", "replace").splitlines()
    return lines[-n:]
