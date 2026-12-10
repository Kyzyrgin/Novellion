from pathlib import Path

from _world import (
    Finding,
    exit_code,
    format_findings,
    load_world,
    names_of,
    parse_frontmatter,
    run_cli,
    strip_link,
)

ROOT = Path(__file__).resolve().parents[1]


def test_inline_and_block_lists():
    fields, body = parse_frontmatter(
        '---\naliases: [Ash Court, "The Court"]\nrelated:\n  - "[[Saltmere]]"\n  - "[[Tidecalling]]"\n---\nBody'
    )
    assert fields["aliases"] == ["Ash Court", "The Court"]
    assert fields["related"] == ["[[Saltmere]]", "[[Tidecalling]]"]
    assert body.strip() == "Body"


def test_scalar_values_are_unquoted():
    fields, _ = parse_frontmatter('---\nstatus: "Canon"\ntype: place\nupdated:\n---\n')
    assert fields == {"status": "Canon", "type": "place", "updated": ""}


def test_no_or_unclosed_frontmatter_is_not_an_error():
    assert parse_frontmatter("Just notes") == ({}, "Just notes")
    text = "---\nstatus: Canon\nnever closed"
    assert parse_frontmatter(text) == ({}, text)


def test_title_falls_back_to_stem(make_world):
    root = make_world({"Queen Ysolde.md": "no frontmatter", "b.md": "---\ntitle: The Salt Wardens\n---\n"})
    assert [e.title for e in load_world(root)] == ["Queen Ysolde", "The Salt Wardens"]


def test_skips_dot_folders_and_non_md(make_world):
    root = make_world(
        {
            ".obsidian/app.json": "{}",
            ".obsidian/workspace.md": "x",
            "maps/map.png": b"\x89PNG",
            "places/a.md": "x",
        }
    )
    assert [e.path.name for e in load_world(root)] == ["a.md"]


def test_non_ascii_names(make_world):
    root = make_world({"Ærendal.md": "---\naliases: [Érendal]\n---\n"})
    assert names_of(load_world(root)[0]) == ["Ærendal", "Érendal"]


def test_strip_link():
    assert [strip_link(v) for v in ["[[A|b]]", "[[A#h]]", "[[A.md]]", "A", " [[A B]] "]] == ["A", "A", "A", "A", "A B"]


def test_format_order_and_exit_code(tmp_path):
    f = [Finding("warning", tmp_path / "b.md", "w"), Finding("error", tmp_path / "a.md", "e")]
    assert format_findings(f, tmp_path).splitlines() == ["ERROR\ta.md\te", "WARNING\tb.md\tw"]
    assert exit_code(f) == 1 and exit_code([]) == 0
    assert format_findings([], tmp_path) == "No issues found."


def test_run_cli_missing_folder(tmp_path, capsys):
    assert run_cli([str(tmp_path / "nope")], lambda entries: [], "x") == 2
    assert "nope" in capsys.readouterr().err


def test_run_cli_prints_findings(make_world, capsys):
    root = make_world({"a.md": ""})
    code = run_cli([str(root)], lambda entries: [Finding("error", entries[0].path, "bad")], "x")
    assert code == 1
    assert capsys.readouterr().out.strip() == "ERROR\ta.md\tbad"


# --- final-review fixes -------------------------------------------------------
import os
import subprocess
import sys as _sys

SCRIPTS = ROOT / "novellion" / "scripts"


def _run(args, env_extra, world):
    env = dict(os.environ, **env_extra)
    return subprocess.run([_sys.executable, *args, str(SCRIPTS / "check_links.py"), str(world)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)


def test_cli_survives_a_non_utf8_console(make_world):
    world = make_world({"Ōmura.md": "[[Nowhere]]", "b.md": "[[Ōmura]]"})
    result = _run([], {"PYTHONIOENCODING": "cp1252"}, world)
    assert "Traceback" not in result.stderr and result.returncode == 1


def test_cli_runs_in_isolated_mode(make_world):
    world = make_world({"a.md": "[[b]]", "b.md": "[[a]]"})
    result = _run(["-I"], {}, world)
    assert result.returncode == 0, result.stderr
