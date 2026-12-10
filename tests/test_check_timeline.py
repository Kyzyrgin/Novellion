import ast
import sys
from pathlib import Path

from _world import load_world
from check_timeline import find_timeline_issues, main

ROOT = Path(__file__).resolve().parents[1]


def imported_top_level_modules(script: Path):
    tree = ast.parse(script.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.module.split(".")[0]


def test_dies_before_birth(make_world):
    f = find_timeline_issues(load_world(make_world({"a.md": "---\nborn: 40\ndied: 12\n---\n"})))
    assert [(x.severity, x.message) for x in f] == [("error", "Dies before birth (born 40, died 12)")]


def test_ends_before_it_starts(make_world):
    f = find_timeline_issues(load_world(make_world({"war.md": "---\nstart: 300\nend: 290\n---\n"})))
    assert [(x.severity, x.message) for x in f] == [("error", "Ends before it starts (start 300, end 290)")]


def test_negative_years_are_fine(make_world):
    assert find_timeline_issues(load_world(make_world({"a.md": "---\nborn: -40\ndied: 12\n---\n"}))) == []


def test_participant_not_yet_born(make_world):
    root = make_world(
        {
            "Queen Ysolde.md": "---\naliases: [Ysolde]\nborn: 312\n---\n",
            "coronation.md": '---\nstart: 305\nparticipants: ["[[Ysolde]]"]\n---\n',
        }
    )
    f = find_timeline_issues(load_world(root))
    assert [(x.severity, x.path.name) for x in f] == [("warning", "coronation.md")]
    assert "305" in f[0].message and "312" in f[0].message


def test_participant_already_dead(make_world):
    root = make_world(
        {"Orin.md": "---\nborn: 200\ndied: 250\n---\n", "pact.md": "---\nstart: 260\nparticipants: [Orin]\n---\n"}
    )
    f = find_timeline_issues(load_world(root))
    assert [x.severity for x in f] == ["warning"] and "died in 250" in f[0].message


def test_non_integer_year_is_info_not_crash(make_world):
    f = find_timeline_issues(
        load_world(make_world({"a.md": "---\nborn: Year 3 of the Ember Age\ndied: 12\n---\n"}))
    )
    assert [(x.severity, x.message) for x in f] == [
        ("info", "Year not checked: born = 'Year 3 of the Ember Age'")
    ]


def test_main_exit_codes(make_world):
    assert main([str(make_world({"a.md": "---\nborn: 40\ndied: 12\n---\n"}))]) == 1
    assert main([str(make_world({"a.md": "---\nborn: 10\ndied: 12\n---\n"}))]) == 0


def test_scripts_use_only_the_standard_library():
    for script in (ROOT / "novellion" / "scripts").glob("*.py"):
        for name in imported_top_level_modules(script):
            assert name in sys.stdlib_module_names or name == "_world", (script.name, name)
