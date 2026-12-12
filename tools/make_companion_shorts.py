"""Build the MainStay TV companion shorts from the artist-spotlight scripts."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_MARKER = re.compile(r"^\[(\d+):(\d{2})\]")


@dataclass(frozen=True)
class Caption:
    """One spoken caption card, keyed by its start time in seconds."""

    start: float
    text: str


def parse_captions(path: Path) -> list[Caption]:
    """Read a script and return its spoken lines as timed caption cards.

    A ``[m:ss]`` marker starts a card; any stage direction in parentheses on
    that same line is ignored and the next non-empty line is the card text.
    The script's second ``---`` delimiter opens the editor notes, so parsing
    stops there.
    """
    captions: list[Caption] = []
    pending: float | None = None
    delimiters = 0

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if line == "---":
            delimiters += 1
            if delimiters == 2:
                break
            pending = None
            continue

        marker = _MARKER.match(line)
        if marker:
            minutes, seconds = (int(part) for part in marker.groups())
            pending = float(minutes * 60 + seconds)
            continue

        if not line or pending is None:
            continue

        captions.append(Caption(pending, line))
        pending = None

    return sorted(captions, key=lambda caption: caption.start)
