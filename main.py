#!/usr/bin/env python3
"""The dog's one-line Yelp review of laundry day.

Round 3 of the make.fun bounty "Your Dog's One-Line Yelp Review of Living
With You". Rounds 1 and 2 both finished near the bottom with zero judge
wins (1955 of 1973, then 2304 of 2309), so this round takes a genuinely
different angle again: the dog's scent is its property, and "fresh" is
the insult.

Three original variants were drafted; only the sharpest was built:

A. Laundry day (CHOSEN): the human washes the blanket every Sunday and
   returns it smelling of nothing, calling that fresh -- while the dog
   spent this file's own line count in days building that smell. Freshest
   angle in the field (no other dog review treats scent as real estate),
   tightest wording (31 words), and the punchline lands on the last word:
   "smell".
B. Doorbell (rejected): the bell rings a countable number of times a
   week, nobody answers it for the dog, and the human leaps up like it
   might be pizza, then comes back empty-pawed and lies about it. The
   "lies about it" twist is good, but pizza-at-the-door is a familiar
   gag and "empty-pawed" is cute on top of cute.
C. Fridge light (rejected): the fridge opens a countable number of times
   a day, twice for the dog, and the light inside is the only member of
   staff who ever shows up on time. The staff framing is a trope every
   dog review uses, and the second number never maps cleanly.

The one number in the review is measured live from this very file -- its
total line count -- so the number is always true of the repository
itself. Comment and TODO counts are measured too, and the guard rejects
the review if any figure in it is not this file's line count.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

WORD_FLOOR = 30
WORD_CEILING = 60
CHAR_CEILING = 260

# Phrases this round must not recycle: round 1's landlord/rent angle and
# vacuum-as-monster bit, the alarm-clock and work-from-home angles, round
# 2's biscuit ceremony, and the Dec 9 edition's chef-typing angle.
BANNED_TROPES = (
    "landlord", "rent", "belly rub", "vacuum", "monster",
    "alarm", "coworker", "chef", "typing",
    "biscuit", "priest", "cat", "same time tomorrow",
)

# Beats the chosen line must carry, so a careless edit cannot hollow it.
REQUIRED_BEATS = (
    "Two stars", "laundry day", "smelling of nothing",
    "calls that fresh", "days building that smell",
)


@dataclass(frozen=True)
class FileFacts:
    """True measurements of this file, counted fresh on every run."""

    lines: int
    comments: int
    todos: int


def tally_source(path: Path) -> FileFacts:
    """Count lines, #-comment lines and open TODOs in this file.

    TODOs are counted only inside comment lines, so the counting code's
    own string literals can never be mistaken for an open chore.
    """
    rows = path.read_text(encoding="utf-8").splitlines()
    comment_rows = [row for row in rows if row.lstrip().startswith("#")]
    return FileFacts(
        lines=len(rows),
        comments=len(comment_rows),
        todos=sum(row.count("TODO") for row in comment_rows),
    )


def compose_review(facts: FileFacts) -> str:
    """Assemble the dog's review from the file's own measurements."""
    return (
        "Two stars for laundry day: my human washes my blanket every "
        f"single Sunday, returns it smelling of nothing again, and calls "
        f"that fresh — I spent {facts.lines} days building that smell."
    )


def vet_review(line: str, facts: FileFacts) -> None:
    """Reject any review that breaks the brief before it is published."""
    if "\n" in line or "\r" in line:
        raise SystemExit("review must be exactly one line")
    words = line.split()
    if not WORD_FLOOR <= len(words) <= WORD_CEILING:
        raise SystemExit(
            f"review must be {WORD_FLOOR}-{WORD_CEILING} words, got {len(words)}"
        )
    if len(line) > CHAR_CEILING:
        raise SystemExit(f"review over {CHAR_CEILING} chars: {len(line)}")
    if not line.endswith("."):
        raise SystemExit("review must end with a full stop")
    if line.count(".") != 1:
        raise SystemExit("review must be exactly one sentence")
    for beat in REQUIRED_BEATS:
        if beat not in line:
            raise SystemExit(f"review lost a required beat: {beat!r}")
    lowered = line.lower()
    for trope in BANNED_TROPES:
        if trope in lowered:
            raise SystemExit(f"review recycles a banned trope: {trope!r}")
    if not line.startswith("Two stars"):
        raise SystemExit("review must open with its star verdict")
    if not line.endswith("smell."):
        raise SystemExit("review must land its punchline on the last word")
    figures = [int(n) for n in re.findall(r"\d+", line)]
    if figures != [facts.lines]:
        raise SystemExit(
            "every number in the review must be this file's line count"
        )
    if line.count("—") != 1:
        raise SystemExit("review must turn on exactly one em-dash")
    if line.count(str(facts.lines)) != 1:
        raise SystemExit("the file's line count must appear exactly once")


def emit_review(line: str) -> Path:
    """Write the review to entry.txt and verify it reads back identical."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    target = Path(out_dir) / "entry.txt" if out_dir else Path(__file__).resolve().parent / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")
    os.chmod(target, 0o644)
    if target.read_text(encoding="utf-8") != line + "\n":
        raise SystemExit("entry.txt did not read back byte-identical")
    return target


# TODO: hide one sock where the wash can never reach it.
def main() -> None:
    """Measure, build, vet, publish, then print the review."""
    facts = tally_source(Path(__file__).resolve())
    line = compose_review(facts)
    vet_review(line, facts)
    target = emit_review(line)
    print(line)
    print(f"[wrote {target}]")


if __name__ == "__main__":
    main()
