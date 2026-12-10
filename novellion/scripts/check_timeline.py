"""Find timeline errors in a world's notes.

Usage: python check_timeline.py <world_dir>

Reads whole-number years (negatives allowed) from the frontmatter fields
born, died, start and end, and the list field participants. Flags deaths
before births, events that end before they start, and participants who
aren't alive when an event starts. Values that aren't whole numbers are
reported as not checked. Standard library only.
"""
from __future__ import annotations

import re
import sys
from typing import Dict, List, Optional

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I too

from _world import Entry, Finding, field_list, names_of, run_cli, strip_link

YEAR_FIELDS = ("born", "died", "start", "end")
WHOLE_NUMBER = re.compile(r"^[+-]?\d+$")


def _years(entry: Entry, findings: List[Finding]) -> Dict[str, int]:
    years: Dict[str, int] = {}
    for field in YEAR_FIELDS:
        value = entry.fields.get(field)
        if value is None or value == "" or value == []:
            continue
        text = value if isinstance(value, str) else ", ".join(value)
        if WHOLE_NUMBER.match(text.strip()):
            years[field] = int(text)
        else:
            findings.append(Finding("info", entry.path, f"Year not checked: {field} = '{text}'"))
    return years


def find_timeline_issues(entries: List[Entry]) -> List[Finding]:
    findings: List[Finding] = []
    years_of: Dict[int, Dict[str, int]] = {}
    for entry in entries:
        years = _years(entry, findings)
        years_of[id(entry)] = years
        if "born" in years and "died" in years and years["died"] < years["born"]:
            findings.append(
                Finding("error", entry.path, f"Dies before birth (born {years['born']}, died {years['died']})")
            )
        if "start" in years and "end" in years and years["end"] < years["start"]:
            findings.append(
                Finding("error", entry.path, f"Ends before it starts (start {years['start']}, end {years['end']})")
            )

    by_name: Dict[str, Entry] = {}
    for entry in entries:
        for name in [*names_of(entry), entry.path.stem]:
            by_name.setdefault(name.casefold(), entry)

    for entry in entries:
        start = years_of[id(entry)].get("start")
        if start is None:
            continue
        for raw in field_list(entry, "participants"):
            name = strip_link(raw)
            person = by_name.get(name.casefold())
            if person is None:
                continue
            life = years_of[id(person)]
            if "born" in life and start < life["born"]:
                findings.append(
                    Finding("warning", entry.path, f"{name} takes part in year {start} but is born in {life['born']}")
                )
            elif "died" in life and start > life["died"]:
                findings.append(
                    Finding("warning", entry.path, f"{name} takes part in year {start} but died in {life['died']}")
                )
    return findings


def main(argv: Optional[List[str]] = None) -> int:
    return run_cli(argv, find_timeline_issues, "check_timeline.py")


if __name__ == "__main__":
    sys.exit(main())
