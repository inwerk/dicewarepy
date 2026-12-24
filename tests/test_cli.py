import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """Run the command-line script with the given arguments."""
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "cli.py"), *args],
        check=False,
        env=os.environ | {"PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
    )


def test_cli():
    """The CLI must print the requested number of words."""
    result = run_cli("-n", "8", "-l", "de")
    assert result.returncode == 0, result.stderr
    assert len(result.stdout.split()) == 8


@pytest.mark.parametrize("args", [["-n"], ["-n", "0"], ["-l"], ["-l", "la"]])
def test_cli_invalid_arguments(args: list[str]):
    """The CLI must report invalid arguments as usage errors without a traceback."""
    result = run_cli(*args)
    assert result.returncode == 2
    assert "error:" in result.stderr
    assert "Traceback" not in result.stderr
