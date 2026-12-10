from pathlib import Path

from _world import load_world
from check_links import extract_links, find_link_issues, main

ROOT = Path(__file__).resolve().parents[1]


def test_extract_link_forms():
    text = "[[A]] [[B|shown]] [[C#Sec]] ![[map.png]] ![[D]] [[E.md]] [[Notes.pdf]]"
    assert extract_links(text) == ["A", "B", "C", "D", "E"]


def test_broken_link_is_error_on_the_linking_file(make_world):
    f = find_link_issues(load_world(make_world({"a.md": "See [[Nowhere]]", "b.md": "[[a]]"})))
    broken = [(x.severity, x.path.name, x.message) for x in f if "Broken" in x.message]
    assert broken == [("error", "a.md", "Broken link: [[Nowhere]]")]


def test_alias_and_related_links_resolve(make_world):
    root = make_world(
        {
            "court.md": "---\naliases: [The Court]\n---\n",
            "a.md": '---\nrelated:\n  - "[[b]]"\n---\n[[court|The Court]]',
            "b.md": "[[a]]",
        }
    )
    assert find_link_issues(load_world(root)) == []


def test_link_by_file_name_resolves_when_title_differs(make_world):
    root = make_world({"the-drowned-choir.md": "---\ntitle: The Drowned Choir\n---\n[[b]]", "b.md": "[[the-drowned-choir]]"})
    assert find_link_issues(load_world(root)) == []


def test_dotted_names_are_not_file_extensions():
    assert extract_links("[[St. Ives]] [[Year 3.5]]") == ["St. Ives", "Year 3.5"]


def test_links_match_case_insensitively(make_world):
    root = make_world({"Salt Wardens.md": "[[b]]", "b.md": "[[salt wardens]]"})
    assert find_link_issues(load_world(root)) == []


def test_orphans_and_exemptions(make_world):
    root = make_world(
        {
            "core.md": "---\ntype: world-core\n---\n",
            "ledger.md": "---\ntype: canon-ledger\n---\n",
            "lonely.md": "[[lonely]]",
            "README.md": "",
        }
    )
    f = find_link_issues(load_world(root))
    assert [(x.severity, x.path.name, x.message) for x in f] == [("warning", "lonely.md", "Orphan: nothing links here")]


def test_link_to_deprecated_is_warning(make_world):
    root = make_world({"old.md": "---\nstatus: Deprecated\n---\n[[new]]", "new.md": "[[old]]"})
    f = find_link_issues(load_world(root))
    assert [(x.severity, x.path.name, x.message) for x in f] == [
        ("warning", "new.md", "Links to Deprecated entry [[old]]")
    ]


def test_main_exit_codes(make_world):
    assert main([str(make_world({"a.md": "[[Nowhere]]", "b.md": "[[a]]"}))]) == 1
    assert main([str(make_world({"a.md": "[[b]]", "b.md": "[[a]]"}))]) == 0


# --- final-review fixes -------------------------------------------------------

def test_title_or_alias_only_link_warns(make_world):
    root = make_world({"salt-wardens.md": "---\ntitle: Salt Wardens\naliases: [Wardens]\n---\n[[b]]",
                       "b.md": "[[Salt Wardens]] [[Wardens]]"})
    f = find_link_issues(load_world(root))
    assert [(x.severity, x.path.name) for x in f] == [("warning", "b.md"), ("warning", "b.md")]
    assert all("not a file name" in x.message for x in f)


def test_non_markdown_link_in_related_is_ignored(make_world):
    root = make_world({"a.md": '---\nrelated: ["[[map.png]]", "[[b]]"]\n---\n', "b.md": "[[a]]"})
    assert find_link_issues(load_world(root)) == []


def test_folder_path_links_resolve(make_world):
    root = make_world({"Systems/Tidecalling.md": "[[Places/Varenhold#Harbour]]", "Places/Varenhold.md": "[[Systems/Tidecalling]]"})
    assert find_link_issues(load_world(root)) == []


def test_long_attachment_extensions_and_dotted_names():
    assert extract_links("![[Family Tree.canvas]] [[Map.excalidraw]] [[King Aed.II]]") == ["King Aed.II"]


def test_escaped_pipe_in_tables_resolves(make_world):
    root = make_world({"b.md": "[[a]]", "a.md": "| [[b\\|Bee]] |"})
    assert find_link_issues(load_world(root)) == []
