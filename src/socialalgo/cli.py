"""`socialalgo` CLI entrypoint.

M1 surface area: persona loading + validation. Future milestones add
provisioning, runner, and report subcommands.
"""

from __future__ import annotations

import sys
from pathlib import Path

import click

from socialalgo import __version__
from socialalgo.personas import (
    PersonaValidationError,
    dump_persona,
    load_persona,
)


@click.group()
@click.version_option(__version__, prog_name="socialalgo")
def cli() -> None:
    """Persona-driven TikTok/Instagram audit agent."""


@cli.group()
def personas() -> None:
    """Manage persona definitions."""


@personas.command("validate")
@click.argument(
    "paths",
    nargs=-1,
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
def personas_validate(paths: tuple[Path, ...]) -> None:
    """Validate one or more persona YAML files against the schema."""
    failures = 0
    for path in paths:
        try:
            persona = load_persona(path)
        except PersonaValidationError as exc:
            click.echo(str(exc), err=True)
            failures += 1
            continue
        click.echo(f"OK  {path}  id={persona.id}  platforms={','.join(persona.platforms)}")
    if failures:
        sys.exit(1)


@personas.command("show")
@click.argument(
    "path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
def personas_show(path: Path) -> None:
    """Re-emit a persona YAML after schema round-trip (handy for diffs / linting)."""
    persona = load_persona(path)
    click.echo(dump_persona(persona))


if __name__ == "__main__":
    cli()
