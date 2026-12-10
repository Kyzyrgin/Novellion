"""Structure checks for the skill folder: the shape every guide must keep."""
import hashlib
import re
from pathlib import Path

import pytest

from _world import parse_frontmatter

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "novellion"

REQUIRED = {"status", "type", "aliases", "related", "updated"}
# Names from the author's private worlds that must never ship. Stored as SHA-256 hashes of the
# case-folded word or two-word phrase, so the guard itself doesn't publish them.
BANNED_HASHES = {
    "6092458a60561eabe666a198a3b9f804ca43b798c3601544766c8857b553fd02",
    "9db592e307cbdc6e743f3834bda41ddee7ae7dde2536972903701b4ddc2ff99c",
    "6746379dc504214ea2f29ab61b9a2367a6af514fc8f6632a2dee71f7ee3c93ad",
    "f6f625f2bac5de58b1936383873de0df4b43dfce1147872a75a53a0c5933f5b6",
    "f116ebcbb8c3686f8fdae62ccf5da550f821a03418b615e9e4a7cce3d0d983fa",
    "fcd6474b038c9e5576760fdb12fcb450d0f7042f7d73e2951d033564dccf4b0d",
}


def headings(path):
    """Every '## ' heading's text, in order."""
    return [line[3:].strip() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.startswith("## ")]


@pytest.mark.parametrize("name", ["world-core", "canon-ledger", "entry"])
def test_template_frontmatter(name):
    fields, _ = parse_frontmatter((SKILL / "templates" / f"{name}.md").read_text(encoding="utf-8"))
    assert REQUIRED <= fields.keys()


def test_ledger_and_entry_sections():
    assert {"Decisions", "Open questions", "Deprecated"} <= set(headings(SKILL / "templates/canon-ledger.md"))
    assert {"Proposed within settled canon", "Open threads", "Related"} <= set(headings(SKILL / "templates/entry.md"))


def _phrase_hashes(text):
    words = re.findall(r"[^\W\d_]+", text.casefold())
    phrases = words + [f"{a} {b}" for a, b in zip(words, words[1:])]
    return {hashlib.sha256(p.encode()).hexdigest() for p in phrases}


def test_no_private_lore():
    for folder in (SKILL, ROOT / "examples", ROOT / "evals"):
        for path in folder.rglob("*") if folder.exists() else []:
            if path.suffix in {".md", ".json"}:
                assert not _phrase_hashes(path.read_text(encoding="utf-8")) & BANNED_HASHES, path


def test_relative_links_resolve():
    for path in SKILL.rglob("*.md"):
        for target in re.findall(r"\]\((?!https?://)([^)#]+\.md)\)", path.read_text(encoding="utf-8")):
            assert (path.parent / target).resolve().exists(), (path, target)


MODULE_SECTIONS = ["Core questions", "Plausibility checks", "Clichés and twists", "Ripples", "Stress-test angles"]
MODULES = ["foundations", "land-and-life", "peoples", "history", "systems", "characters", "naming"]
LENSES = [
    "Historian",
    "Geographer and ecologist",
    "Biologist",
    "Economist",
    "Political analyst",
    "Game designer (the min-maxer)",
    "Narrative designer",
    "Creative director (originality)",
    "Physicist (plausibility)",
]


@pytest.mark.parametrize("name", MODULES)
def test_module_sections(name):
    assert headings(SKILL / "modules" / f"{name}.md") == MODULE_SECTIONS


def test_lenses():
    assert headings(SKILL / "lenses.md") == LENSES


def test_guides_stay_short():
    for path in [SKILL / "lenses.md", *SKILL.glob("modules/*.md"), *SKILL.glob("workflows/*.md")]:
        assert len(path.read_text(encoding="utf-8").splitlines()) <= 200, path


def test_systems_carries_power_angles():
    text = (SKILL / "modules/systems.md").read_text(encoding="utf-8").lower()
    for angle in ["loopholes", "infinite", "a million users", "why doesn't everyone", "cost", "weaker user", "counters"]:
        assert angle in text, angle


WORKFLOW_SECTIONS = ["When to use", "Steps", "Depth", "Output", "Never"]
WORKFLOWS = ["co-build", "quick-build", "audit", "stress-test", "docs-setup"]


@pytest.mark.parametrize("name", WORKFLOWS)
def test_workflow_sections(name):
    assert headings(SKILL / "workflows" / f"{name}.md") == WORKFLOW_SECTIONS


def test_co_build_contract():
    text = (SKILL / "workflows/co-build.md").read_text(encoding="utf-8")
    assert "Is there anything already in your head for this that must be in it?" in text
    for row in ["Questions first", "Stage by stage", "brief first"]:
        assert row in text


def test_quick_build_contract():
    text = (SKILL / "workflows/quick-build.md").read_text(encoding="utf-8")
    assert "Proposed" in text and "five questions" in text and "stress test" in text.lower()


def test_lorebreaker_contract():
    text = (SKILL / "workflows/stress-test.md").read_text(encoding="utf-8")
    for word in ["Lorebreaker", "Breaks", "Strains", "Holds", "canon change first"]:
        assert word in text, word


def test_audit_names_the_scripts():
    text = (SKILL / "workflows/audit.md").read_text(encoding="utf-8")
    assert all(s in text for s in ["check_names.py", "check_links.py", "check_timeline.py"])


def test_docs_setup_contract():
    text = (SKILL / "workflows/docs-setup.md").read_text(encoding="utf-8")
    assert all(f in text for f in ["status", "type", "aliases", "related", "updated"])
    assert all(t in text for t in ["world-core.md", "canon-ledger.md", "entry.md"])


def test_skill_frontmatter():
    fields, _ = parse_frontmatter((SKILL / "SKILL.md").read_text(encoding="utf-8"))
    assert fields["name"] == "novellion"
    description = fields["description"]
    assert len(description) <= 200  # the Claude app caps uploaded skill descriptions at 200 characters
    d = description.lower()
    assert all(k in d for k in ["worldbuilding", "lore", "setting", "magic", "power system", "canon", "consistency"])


def test_skill_md_is_short_and_complete():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) <= 300
    assert all(w in text for w in ["Canon", "Provisional", "Proposed", "Deprecated", "Quick", "Standard", "Deep", "Exhaustive"])
    assert "Silence is not approval" in text
    targets = [f"workflows/{w}.md" for w in WORKFLOWS] + [
        "lenses.md",
        "templates/world-core.md",
        "templates/canon-ledger.md",
        "templates/entry.md",
    ]
    for target in targets:
        assert f"]({target})" in text, target


def test_readme_license_and_changelog():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for s in ["Tear it down. Build it up.", "Lorebreaker", "Novel", "Lion", "Claude Code", "MIT"]:
        assert s in readme, s
    assert "<!--" not in readme, "README still has a placeholder"
    lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in lic and "Lamar Henry" in lic
    assert "## 1.0.0" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


# --- final-review fixes -------------------------------------------------------

def test_readme_install_creates_the_skills_folder_and_names_the_plugins_route():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "mkdir -p ~/.claude/skills && cp -r novellion/novellion ~/.claude/skills/" in readme
    assert "mkdir -p .claude/skills" in readme
    assert "Upload plugin" in readme and "Customize > Skills" in readme


def test_description_names_the_common_asks():
    fields, _ = parse_frontmatter((SKILL / "SKILL.md").read_text(encoding="utf-8"))
    d = fields["description"].lower()
    assert all(k in d for k in ["names", "factions", "history"])


def test_docs_setup_tells_the_truth_about_obsidian_links_and_labels():
    text = (SKILL / "workflows/docs-setup.md").read_text(encoding="utf-8")
    assert "file name" in text
    assert "otherwise Provisional" not in text


def test_lore_guard_keeps_the_names_out_of_the_repo():
    assert BANNED_HASHES and all(re.fullmatch(r"[0-9a-f]{64}", h) for h in BANNED_HASHES)
    assert not [l for l in Path(__file__).read_text(encoding="utf-8").splitlines() if l.startswith("BANNED =")]


def test_readme_opens_with_the_banner():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert (ROOT / "assets" / "banner.gif").exists()
    first_lines = "\n".join(readme.splitlines()[:6])
    assert 'src="assets/banner.gif"' in first_lines and "alt=" in first_lines
