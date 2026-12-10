from pathlib import Path

from _world import load_world
from check_names import find_name_issues, main

ROOT = Path(__file__).resolve().parents[1]


def test_case_only_clash_is_error(make_world):
    root = make_world({"a.md": "---\ntitle: Varenhold\n---\n", "b.md": "---\naliases: [varenhold]\n---\n"})
    f = find_name_issues(load_world(root))
    assert [x.severity for x in f] == ["error"] and "Name clash" in f[0].message


def test_clash_is_reported_once_on_the_later_file(make_world):
    root = make_world({"a.md": "---\ntitle: Varenhold\n---\n", "b.md": "---\ntitle: Varenhold\n---\n"})
    f = find_name_issues(load_world(root))
    assert [(x.severity, x.path.name) for x in f] == [("error", "b.md")]


def test_near_clash_is_warning(make_world):
    root = make_world({"Varenhold.md": "", "Varenholt.md": ""})
    f = find_name_issues(load_world(root))
    assert [x.severity for x in f] == ["warning"] and "Near clash" in f[0].message


def test_accent_only_difference_is_warning(make_world):
    root = make_world({"Érendal.md": "", "Erendal.md": ""})
    assert [x.severity for x in find_name_issues(load_world(root))] == ["warning"]


def test_short_names_skip_fuzzy_match(make_world):
    assert find_name_issues(load_world(make_world({"Ash.md": "", "Ask.md": ""}))) == []


def test_own_aliases_never_clash(make_world):
    root = make_world({"Saltmere.md": "---\naliases: [Saltmere Isles, saltmere]\n---\n"})
    assert find_name_issues(load_world(root)) == []


def test_unrelated_names_are_clean(make_world):
    root = make_world({"Saltreach.md": "", "Tidecalling.md": "", "Queen Ysolde.md": ""})
    assert find_name_issues(load_world(root)) == []


def test_main_exit_codes(make_world, capsys):
    assert main([str(make_world({"Varenhold.md": "", "x/varenhold.md": ""}))]) == 1
    assert "Name clash" in capsys.readouterr().out
    assert main([str(make_world({"Saltmere.md": ""}))]) == 0
