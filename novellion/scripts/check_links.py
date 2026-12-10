"""Find broken links, orphan entries and links to Deprecated entries.

Usage: python check_links.py <world_dir>

Reads Obsidian-style wikilinks ([[Target]], [[Target|shown]], [[Target#Heading]],
![[embed]]) in each note's body and in its `related` frontmatter field. Links to
non-markdown files (images, PDFs) are ignored. Standard library only.
"""
from __future__ import annotations

import re
import sys
from typing import Dict, List, Optional, Set

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I too

from _world import Entry, Finding, field_list, names_of, run_cli, strip_link

LINK = re.compile(r"!?\[\[([^\[\]]+)\]\]")
# Attachments Obsidian can link or embed. Anything else after a dot is part of a note's name.
ATTACHMENTS = {
    "png", "jpg", "jpeg", "gif", "bmp", "svg", "webp", "avif", "tif", "tiff", "heic",
    "pdf", "mp3", "wav", "m4a", "ogg", "flac", "3gp", "webm", "mp4", "mov", "mkv", "ogv",
    "canvas", "base", "excalidraw", "drawio", "json", "csv", "txt", "docx", "xlsx", "pptx", "zip",
}
EXEMPT_TYPES = {"world-core", "canon-ledger", "index"}
EXEMPT_STEMS = {"readme", "index"}


def extract_links(text: str) -> List[str]:
    targets = []
    for raw in LINK.findall(text):
        path = raw.replace("\\|", "|").split("|", 1)[0].split("#", 1)[0].strip()
        last = path.rsplit("/", 1)[-1]
        if "." in last and last.rsplit(".", 1)[1].lower() in ATTACHMENTS:
            continue
        target = strip_link(f"[[{raw}]]")
        if target:
            targets.append(target)
    return targets


def _outgoing(entry: Entry) -> List[str]:
    links = extract_links(entry.body)
    for value in field_list(entry, "related"):
        if "[[" in value:
            links.extend(extract_links(value))
        else:
            links.append(strip_link(value))
    return [link for link in links if link]


def _status(entry: Entry) -> str:
    value = entry.fields.get("status", "")
    return value.strip().casefold() if isinstance(value, str) else ""


def _file_key(target: str) -> str:
    """Obsidian resolves [[Folder/Name]] and [[Name]] by the file's name."""
    return target.rsplit("/", 1)[-1].strip().casefold()


def find_link_issues(entries: List[Entry]) -> List[Finding]:
    by_file: Dict[str, Entry] = {}
    by_name: Dict[str, Entry] = {}
    for entry in entries:
        by_file.setdefault(entry.path.stem.casefold(), entry)
        for name in names_of(entry):
            by_name.setdefault(name.casefold(), entry)

    findings: List[Finding] = []
    linked: Set[int] = set()
    for entry in entries:
        seen: Set[str] = set()
        for target in _outgoing(entry):
            key = target.casefold()
            if key in seen:
                continue
            seen.add(key)
            hit = by_file.get(_file_key(target))
            if hit is None:
                hit = by_name.get(key)
                if hit is None:
                    findings.append(Finding("error", entry.path, f"Broken link: [[{target}]]"))
                    continue
                findings.append(Finding(
                    "warning", entry.path,
                    f"Link [[{target}]] matches a title or alias, not a file name; Obsidian won't follow it "
                    f"(link to [[{hit.path.stem}]] instead)",
                ))
            if hit is not entry:
                linked.add(id(hit))
                if _status(hit) == "deprecated" and _status(entry) != "deprecated":
                    findings.append(Finding("warning", entry.path, f"Links to Deprecated entry [[{target}]]"))

    for entry in entries:
        kind = entry.fields.get("type", "")
        exempt = (isinstance(kind, str) and kind.strip().casefold() in EXEMPT_TYPES) or (
            entry.path.stem.casefold() in EXEMPT_STEMS
        )
        if not exempt and id(entry) not in linked:
            findings.append(Finding("warning", entry.path, "Orphan: nothing links here"))
    return findings


def main(argv: Optional[List[str]] = None) -> int:
    return run_cli(argv, find_link_issues, "check_links.py")


if __name__ == "__main__":
    sys.exit(main())
