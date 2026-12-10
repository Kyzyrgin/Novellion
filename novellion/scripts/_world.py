"""Shared helpers for Novellion's checker scripts.

Reads a folder of markdown notes (a plain folder or an Obsidian vault) into
entries, and formats findings. Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple, Union

FieldValue = Union[str, List[str]]

SEVERITY_ORDER = {"error": 0, "warning": 1, "info": 2}


@dataclass
class Entry:
    path: Path
    title: str
    fields: Dict[str, FieldValue]
    body: str


@dataclass(frozen=True)
class Finding:
    severity: str
    path: Path
    message: str


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _split_inline_list(inner: str) -> List[str]:
    """Split the inside of [a, "b, c", [[D]]] on commas outside quotes and brackets."""
    items, current, quote, depth = [], "", "", 0
    for ch in inner:
        if quote:
            current += ch
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
            current += ch
        elif ch == "[":
            depth += 1
            current += ch
        elif ch == "]":
            depth -= 1
            current += ch
        elif ch == "," and depth == 0:
            items.append(current)
            current = ""
        else:
            current += ch
    items.append(current)
    return [_unquote(i) for i in items if i.strip()]


def _parse_value(raw: str) -> FieldValue:
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]") and not raw.startswith("[["):
        return _split_inline_list(raw[1:-1])
    return _unquote(raw)


def parse_frontmatter(text: str) -> Tuple[Dict[str, FieldValue], str]:
    """Return (fields, body). Text without a closed frontmatter block is all body."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return {}, text
    closing = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if closing is None:
        return {}, text

    fields: Dict[str, FieldValue] = {}
    key: Optional[str] = None
    for line in lines[1:closing]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") or stripped == "-":
            if key is not None:
                current = fields.get(key)
                if not isinstance(current, list):
                    current = []
                item = _unquote(stripped[1:])
                if item:
                    current.append(item)
                fields[key] = current
            continue
        match = re.match(r"^([^:#][^:]*):(.*)$", stripped)
        if not match:
            continue
        key = match.group(1).strip()
        fields[key] = _parse_value(match.group(2))
    body = "".join(lines[closing + 1:])
    return fields, body


def load_world(root: Path) -> List[Entry]:
    """Every .md file under root, skipping dot-folders such as .obsidian and .git."""
    root = Path(root)
    entries = []
    for path in sorted(root.rglob("*.md")):
        if any(part.startswith(".") for part in path.relative_to(root).parts):
            continue
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        fields, body = parse_frontmatter(text)
        title = fields.get("title")
        if not isinstance(title, str) or not title.strip():
            title = path.stem
        entries.append(Entry(path=path, title=title.strip(), fields=fields, body=body))
    return entries


def strip_link(value: str) -> str:
    """Turn [[Target|shown]], [[Target#heading]] or [[Target.md]] into Target."""
    value = value.strip()
    if value.startswith("!"):
        value = value[1:]
    if value.startswith("[[") and value.endswith("]]"):
        value = value[2:-2]
    value = value.replace("\\|", "|")  # Obsidian tables escape the pipe: [[Target\|shown]]
    value = value.split("|", 1)[0].split("#", 1)[0].strip()
    if value.lower().endswith(".md"):
        value = value[:-3]
    return value.strip()


def field_list(entry: Entry, key: str) -> List[str]:
    """A frontmatter field as a list, whether it was written as a list or a single value."""
    value = entry.fields.get(key)
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return value
    return [value]


def names_of(entry: Entry) -> List[str]:
    """The entry's title followed by its aliases."""
    names = [entry.title]
    for alias in field_list(entry, "aliases"):
        cleaned = strip_link(alias)
        if cleaned:
            names.append(cleaned)
    return names


def _relative(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def format_findings(findings: List[Finding], root: Path) -> str:
    if not findings:
        return "No issues found."
    ordered = sorted(
        findings,
        key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), _relative(f.path, root), f.message),
    )
    return "\n".join(f"{f.severity.upper()}\t{_relative(f.path, root)}\t{f.message}" for f in ordered)


def exit_code(findings: List[Finding]) -> int:
    return 1 if any(f.severity == "error" for f in findings) else 0


def run_cli(
    argv: Optional[List[str]],
    check: Callable[[List[Entry]], List[Finding]],
    prog: str,
) -> int:
    parser = argparse.ArgumentParser(prog=prog, description="Check a folder of world notes.")
    parser.add_argument("world_dir", help="folder of markdown notes (a plain folder or an Obsidian vault)")
    args = parser.parse_args(argv)
    # Names can hold any letter; don't let a Windows console code page crash the report.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    root = Path(args.world_dir)
    if not root.is_dir():
        print(f"{prog}: no such folder: {root}", file=sys.stderr)
        return 2
    findings = check(load_world(root))
    print(format_findings(findings, root))
    return exit_code(findings)
