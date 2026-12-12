import json
import re
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

from param_validator import SCHEMA_PATH, validate_file

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
VALID = sorted((FIXTURES / "valid").glob("*.json"))
INVALID = FIXTURES / "invalid"
CASES = re.findall(
    r"^\| (invalid-\S+\.json) \| `([^`]+)` \| `([^`]+)` \|",
    (INVALID / "manifest.md").read_text(encoding="utf-8"),
    re.MULTILINE,
)
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def cli(path, exit_code):
    result = subprocess.run(
        [sys.executable, "-m", "param_validator", str(path)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    assert result.returncode == exit_code, result
    assert not result.stderr
    return [json.loads(line) for line in result.stdout.splitlines()]


def test_coverage():
    assert len(VALID) == 4
    assert len(CASES) == 12
    assert sorted(row[0] for row in CASES) == sorted(p.name for p in INVALID.glob("*.json"))


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.stem)
def test_valid(path):
    report = validate_file(path)
    assert not report.errors
    data = json.loads(path.read_text(encoding="utf-8"))
    assert report.strict_params == data.get("strictParams", [])
    assert set(report.flexible_params) == set(data["params"]) - set(report.strict_params)
    assert cli(path, 0) == [{
        "strictParams": report.strict_params, "flexibleParams": report.flexible_params,
    }]


@pytest.mark.parametrize("filename,code,path", CASES)
def test_invalid(filename, code, path):
    source = INVALID / filename
    error, = validate_file(source).errors
    assert (error.code, error.path) == (code, path)
    assert error.constraint.strip()
    assert error.expected is not None and error.actual is not None
    assert error.expected != error.actual
    diagnostic, _ = cli(source, 1)
    assert diagnostic == asdict(error)


def test_wall_thickness_comparison():
    source, = INVALID.glob("*-wall-thickness-below-minimum.json")
    error, = validate_file(source).errors
    assert error.constraint == "thick >= thresholds.minWallThickness"
    assert error.expected == SCHEMA["thresholds"]["minWallThickness"]
    assert error.actual == json.loads(source.read_text(encoding="utf-8"))["params"]["thick"]
    assert error.actual < error.expected
