"""The Saltreach demo world must hold exactly the flaws planted in it."""
from pathlib import Path

from _world import load_world
from check_links import find_link_issues
from check_names import find_name_issues
from check_timeline import find_timeline_issues

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "examples" / "saltreach"
REQUIRED = {"status", "type", "aliases", "related", "updated"}


def test_every_entry_has_the_required_fields():
    entries = load_world(WORLD)
    assert len(entries) >= 10
    for entry in entries:
        assert REQUIRED <= entry.fields.keys(), entry.path.name


def test_scripts_find_exactly_the_planted_flaws():
    entries = load_world(WORLD)

    names = find_name_issues(entries)
    assert [x.severity for x in names] == ["warning"] and "Varenhol" in names[0].message

    links = find_link_issues(entries)
    assert {(x.severity, x.path.name, x.message.split(":")[0]) for x in links} == {
        ("error", "Varenhold.md", "Broken link"),
        ("warning", "The Lone Lighthouse.md", "Orphan"),
        ("warning", "Salt Wardens.md", "Links to Deprecated entry [[The Drowned Choir]]"),
    }

    timeline = find_timeline_issues(entries)
    assert [(x.severity, x.path.name) for x in timeline] == [("warning", "Coronation of Ysolde.md")]


def test_answer_key_lists_seven_flaws():
    key = (ROOT / "evals" / "saltreach-answer-key.md").read_text(encoding="utf-8")
    assert all(f"{n}." in key for n in range(1, 8))
