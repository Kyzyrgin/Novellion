import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the skill folder that gets zipped
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "novellion" / "scripts"))


@pytest.fixture
def make_world(tmp_path):
    """Return a function that writes {relative path: text or bytes} under a fresh world folder."""
    counter = {"n": 0}

    def _make(files):
        counter["n"] += 1
        root = tmp_path / ("world" if counter["n"] == 1 else f"world{counter['n']}")
        root.mkdir()
        for rel, content in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8")
        return root

    return _make
