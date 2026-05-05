"""YAML <-> Persona round-trip with strict validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from socialalgo.personas.schema import Persona


class PersonaValidationError(Exception):
    """Raised when a persona YAML or dict fails schema validation.

    Wraps Pydantic's ValidationError with a path so CLI output can point at the
    offending file.
    """

    def __init__(self, source: str, errors: list[dict[str, Any]]) -> None:
        self.source = source
        self.errors = errors
        super().__init__(self._format())

    def _format(self) -> str:
        lines = [f"Persona validation failed: {self.source}"]
        for err in self.errors:
            loc = ".".join(str(p) for p in err.get("loc", ()))
            msg = err.get("msg", "")
            lines.append(f"  - {loc or '<root>'}: {msg}")
        return "\n".join(lines)


def load_persona_from_dict(data: dict[str, Any], source: str = "<dict>") -> Persona:
    try:
        return Persona.model_validate(data)
    except ValidationError as exc:
        raise PersonaValidationError(source, exc.errors()) from exc


def load_persona(path: str | Path) -> Persona:
    p = Path(path)
    raw = yaml.safe_load(p.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise PersonaValidationError(
            str(p),
            [{"loc": (), "msg": "top-level YAML must be a mapping"}],
        )
    return load_persona_from_dict(raw, source=str(p))


def dump_persona(persona: Persona) -> str:
    """Round-trip a Persona back to YAML.

    Uses model_dump(mode='json') so enums/dates serialize as their string forms.
    """
    return yaml.safe_dump(
        persona.model_dump(mode="json", exclude_none=True),
        sort_keys=False,
        allow_unicode=True,
    )
