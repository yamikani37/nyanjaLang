"""Golden tests: every example in public/examples must print exactly its .out file.

To add an example: write public/examples/<name>.ny, add it to index.json,
then save its expected output as tests/golden/<name>.out.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from nyanja.runtime import run

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "public" / "examples"
GOLDEN = Path(__file__).resolve().parent / "golden"
FILES = sorted(EXAMPLES.glob("*.ny"))


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_example_matches_golden_output(path):
    expected = (GOLDEN / f"{path.stem}.out").read_text(encoding="utf-8")
    result = run(path.read_text(encoding="utf-8"))
    assert result.errors == ""
    assert result.output == expected


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_cli_runs_example(path):
    proc = subprocess.run(
        [sys.executable, "-m", "nyanja.cli", str(path)],
        capture_output=True, text=True, encoding="utf-8",
        env={"PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"},
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == (GOLDEN / f"{path.stem}.out").read_text(encoding="utf-8")


def test_index_lists_every_example():
    listed = {entry["file"] for entry in json.loads((EXAMPLES / "index.json").read_text())}
    assert listed == {p.name for p in FILES}


def test_there_are_at_least_three_examples():
    assert len(FILES) >= 3
