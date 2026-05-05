"""CLI smoke tests via Click's CliRunner.

Doesn't shell out — calls the CLI in-process so failures surface as Python
tracebacks rather than opaque exit codes.
"""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from socialalgo.cli import cli

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_PERSONA = REPO_ROOT / "personas" / "f18-24-fashion.yaml"


def test_personas_validate_passes_for_example() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["personas", "validate", str(EXAMPLE_PERSONA)])
    assert result.exit_code == 0, result.output
    assert "OK" in result.output
    assert "f18_24_fashion_us" in result.output


def test_personas_validate_fails_for_bad_yaml(tmp_path: Path) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text("id: BAD-ID\n", encoding="utf-8")
    runner = CliRunner()
    result = runner.invoke(cli, ["personas", "validate", str(bad)])
    assert result.exit_code == 1
    assert "validation failed" in result.output.lower()


def test_personas_show_round_trips() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["personas", "show", str(EXAMPLE_PERSONA)])
    assert result.exit_code == 0, result.output
    assert "id: f18_24_fashion_us" in result.output


def test_version_flag_works() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "socialalgo" in result.output
