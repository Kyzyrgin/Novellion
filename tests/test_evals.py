import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = {"co-build", "quick-build", "audit", "stress-test", "docs-setup"}


def test_cases_schema():
    cases = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
    assert len(cases) >= 8 and len({c["id"] for c in cases}) == len(cases)
    for c in cases:
        assert c["workflow"] in WORKFLOWS, c["id"]
        assert isinstance(c["setup"], str), c["id"]
        assert c["prompt"] and c["must"] and isinstance(c["must_not"], list), c["id"]


def test_every_workflow_has_a_case():
    cases = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
    assert {c["workflow"] for c in cases} == WORKFLOWS
