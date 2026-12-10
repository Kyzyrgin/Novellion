"""Find names that clash or nearly clash across a world's notes.

Usage: python check_names.py <world_dir>

An exact match (ignoring case) between two different entries is an error.
A match that differs only by accents, or names that are very similar
(like "Varenhold" and "Varenholt"), is a warning. Standard library only.
"""
from __future__ import annotations

import sys
import unicodedata
from difflib import SequenceMatcher
from typing import List, Optional

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I too

from _world import Entry, Finding, names_of, run_cli


def _plain(name: str) -> str:
    """Case-folded, with accents removed."""
    decomposed = unicodedata.normalize("NFKD", name.casefold())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def find_name_issues(entries: List[Entry], threshold: float = 0.85, min_length: int = 5) -> List[Finding]:
    def close(a: str, b: str) -> bool:
        pa, pb = _plain(a), _plain(b)
        if pa == pb:
            return True
        return min(len(pa), len(pb)) >= min_length and SequenceMatcher(None, pa, pb).ratio() >= threshold

    findings: List[Finding] = []
    for j, later in enumerate(entries):
        for earlier in entries[:j]:
            pairs = [(a, b) for b in names_of(later) for a in names_of(earlier)]
            exact = next(((a, b) for a, b in pairs if a.casefold() == b.casefold()), None)
            near = None if exact else next(((a, b) for a, b in pairs if close(a, b)), None)
            hit = exact or near
            if hit:
                a, b = hit
                label = "Name clash" if exact else "Near clash"
                severity = "error" if exact else "warning"
                where = f"'{a}' ({earlier.path.name}) and '{b}' ({later.path.name})"
                findings.append(Finding(severity, later.path, f"{label}: {where}"))
    return findings


def main(argv: Optional[List[str]] = None) -> int:
    return run_cli(argv, find_name_issues, "check_names.py")


if __name__ == "__main__":
    sys.exit(main())
