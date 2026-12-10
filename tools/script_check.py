#!/usr/bin/env python3
"""Check a MainStay script before it goes to the editor.

Usage:
    python tools/script_check.py scripts/jollof_short.md
    python tools/script_check.py scripts/jollof_short.md --short

Reads only the spoken lines: blocks that start with a `[m:ss]` marker, up to the
next marker, a blank line run, or a `## ` heading (editor notes and headers are
ignored).

Prints word count, read time at 150 wpm, and where each part starts. Then flags:
  FAIL  weak opener
  FAIL  AI-sounding phrase
  FAIL  25+ word sentence
  FAIL  "and then" chain
  WARN  number claim (check it against a source)
  WARN  long video with no tease
  FAIL  missing outro line (brand/outro.txt, when that file exists)

Exit code is 1 if anything failed, otherwise 0. Warnings never fail the run.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WPM = 150

STAMP = re.compile(r"^\[(\d{1,2}):(\d{2})\]\s*(.*)$")

WEAK_OPENERS = (
    "in this video",
    "hey guys",
    "hi guys",
    "welcome back",
    "what's up guys",
    "whats up guys",
    "today i'm going to",
    "today im going to",
    "today we're going to",
    "today were going to",
    "in today's",
    "in todays",
)

AI_PHRASES = (
    "delve",
    "in today's fast-paced",
    "it's important to note",
    "it is important to note",
    "game-changer",
    "game changer",
    "unlock the",
    "elevate your",
    "in the ever-evolving",
    "testament to",
    "navigate the",
    "in the realm of",
    "moreover",
    "furthermore",
    "in conclusion",
    "at the end of the day",
    "let's dive in",
    "lets dive in",
    "buckle up",
)

TEASES = (
    "at the end",
    "by the end",
    "stay to the end",
    "stick around",
    "last thing",
    "before we get there",
)

STAGE_DIRECTION = re.compile(r"\([^)]*\)")

UNITS = r"(?:views|subs|subscribers|words|seconds|minutes|hours|days|weeks|months|years|people|artists|tracks|videos|percent)"
NUMBER_WORD = (
    r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
    r"fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|"
    r"fifty|sixty|seventy|eighty|ninety|hundred|thousand|million)"
)
NUMBER_CLAIM = re.compile(
    rf"(\d[\d,.]*\s*(?:k|m|%|x|{UNITS})\b)"
    rf"|(\b{NUMBER_WORD}(?:[-\s]+{NUMBER_WORD})*\s+{UNITS}\b)",
    re.IGNORECASE,
)


def strip_directions(text: str) -> str:
    return " ".join(STAGE_DIRECTION.sub(" ", text).split())


def spoken_blocks(text: str) -> list[tuple[int, str]]:
    """Return [(seconds, text)] for each timestamped block, stage directions removed."""
    blocks: list[tuple[int, str]] = []
    current_start: int | None = None
    current: list[str] = []

    def flush() -> None:
        nonlocal current_start, current
        if current_start is not None:
            body = strip_directions(" ".join(part for part in current if part)) if current else ""
            # keep a block that is only a stage direction out of the spoken count
            if body:
                blocks.append((current_start, body))
        current_start, current = None, []

    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            flush()
            break
        match = STAMP.match(line)
        if match:
            flush()
            minutes, seconds = int(match.group(1)), int(match.group(2))
            current_start = minutes * 60 + seconds
            if match.group(3):
                current.append(match.group(3))
            continue
        if not line:
            if current_start is not None and current:
                flush()
            continue
        if current_start is not None:
            current.append(line)
    flush()
    return blocks


def words_in(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9'’\-]+", text)


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?…])\s+", text)
    return [part.strip() for part in parts if part.strip()]


def clock(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02d}"


def plain(text: str) -> str:
    """Keep console output readable on Windows code pages."""
    swaps = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
    }
    for source, target in swaps.items():
        text = text.replace(source, target)
    return text.encode("ascii", "replace").decode("ascii")


def outro_line() -> str | None:
    path = ROOT / "brand" / "outro.txt"
    if not path.exists():
        return None
    line = " ".join(path.read_text(encoding="utf-8").split())
    return line or None


def check(path: Path, short: bool) -> int:
    text = path.read_text(encoding="utf-8")
    blocks = spoken_blocks(text)
    if not blocks:
        print(f"FAIL no spoken [m:ss] blocks found in {path}")
        return 1

    full = " ".join(body for _, body in blocks)
    words = words_in(full)
    total_seconds = max(blocks[-1][0], round(len(words) / WPM * 60))

    print(f"{path}")
    print(f"words: {len(words)} | length: {clock(total_seconds)} at {WPM} wpm | parts: {len(blocks)}")
    for start, body in blocks:
        print(f"  {clock(start):>5}  {len(words_in(body)):>3} words  {plain(body[:58])}")

    failures = 0

    def fail(message: str) -> None:
        nonlocal failures
        failures += 1
        print(f"FAIL {message}")

    first = blocks[0][1].lower().lstrip("\"'“”")
    for opener in WEAK_OPENERS:
        if first.startswith(opener):
            fail(f"weak opener: '{blocks[0][1][:60]}'")
            break

    lowered = full.lower()
    for phrase in AI_PHRASES:
        if phrase in lowered:
            fail(f"AI-sounding phrase: '{phrase}'")

    for sentence in sentences(full):
        count = len(words_in(sentence))
        if count >= 25:
            fail(f"{count}-word sentence: '{sentence[:70]}...'")

    chains = len(re.findall(r"\band then\b", lowered))
    if chains:
        fail(f"'and then' chain x{chains} (link beats with 'but' or 'so')")

    for start, body in blocks:
        claim = NUMBER_CLAIM.search(body)
        if claim:
            left = max(0, claim.start() - 18)
            excerpt = body[left:claim.end() + 18]
            print(f"WARN number claim at {clock(start)}: '{plain(excerpt)}' - check the source")

    if not short and total_seconds > 120:
        if not any(tease in lowered for tease in TEASES):
            print("WARN long video with no tease ('at the end...') - add one after the hook")

    line = outro_line()
    if line is None:
        print("INFO brand/outro.txt not set - outro line not checked")
    elif " ".join(line.lower().split()) not in " ".join(lowered.split()):
        fail(f"missing outro line: '{line}'")

    print("OK" if failures == 0 else f"{failures} FAIL")
    return 0 if failures == 0 else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Check a MainStay script.")
    parser.add_argument("path", type=Path)
    parser.add_argument("--short", action="store_true", help="reel/Short: skip the long-video tease check")
    args = parser.parse_args()
    if not args.path.exists():
        print(f"FAIL no such file: {args.path}")
        sys.exit(1)
    sys.exit(check(args.path, args.short))


if __name__ == "__main__":
    main()
