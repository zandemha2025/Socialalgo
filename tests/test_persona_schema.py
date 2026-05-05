"""Persona schema + loader tests.

Round-trip is the canonical M1 acceptance check: load YAML → validate →
re-emit YAML → re-load → equal model. If this stays green, callers (CLI,
provisioner, web UI) can rely on the schema as the single source of truth.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from socialalgo.personas import (
    Persona,
    PersonaValidationError,
    dump_persona,
    load_persona,
    load_persona_from_dict,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_PERSONA = REPO_ROOT / "personas" / "f18-24-fashion.yaml"


def _example_dict() -> dict:
    return yaml.safe_load(EXAMPLE_PERSONA.read_text(encoding="utf-8"))


def test_example_persona_validates() -> None:
    persona = load_persona(EXAMPLE_PERSONA)
    assert persona.id == "f18_24_fashion_us"
    assert persona.profile.location.country == "US"
    assert "tiktok" in persona.platforms
    # Comment policy must exist because comments are enabled.
    assert persona.runtime_policy.comment_policy is not None


def test_yaml_round_trip_is_stable() -> None:
    persona1 = load_persona(EXAMPLE_PERSONA)
    yaml_text = dump_persona(persona1)
    persona2 = Persona.model_validate(yaml.safe_load(yaml_text))
    assert persona1 == persona2


def test_unknown_top_level_field_rejected() -> None:
    data = _example_dict()
    data["wat"] = "nope"
    with pytest.raises(PersonaValidationError) as exc_info:
        load_persona_from_dict(data)
    assert any("wat" in str(e) for e in exc_info.value.errors)


def test_invalid_id_pattern_rejected() -> None:
    data = _example_dict()
    data["id"] = "Not-A-Valid-Id"
    with pytest.raises(PersonaValidationError):
        load_persona_from_dict(data)


def test_warmup_must_end_in_full_policy() -> None:
    data = _example_dict()
    # Drop the final full_policy stage.
    data["warmup"]["stages"] = data["warmup"]["stages"][:-1]
    with pytest.raises(PersonaValidationError) as exc_info:
        load_persona_from_dict(data)
    assert any("full_policy" in err.get("msg", "") for err in exc_info.value.errors)


def test_comments_require_comment_policy() -> None:
    data = _example_dict()
    data["runtime_policy"].pop("comment_policy")
    with pytest.raises(PersonaValidationError) as exc_info:
        load_persona_from_dict(data)
    assert any(
        "comment_policy" in err.get("msg", "") for err in exc_info.value.errors
    )


def test_provisioning_requires_a_signup_channel() -> None:
    data = _example_dict()
    data["provisioning"].pop("email_provider", None)
    data["provisioning"].pop("sms_api", None)
    with pytest.raises(PersonaValidationError) as exc_info:
        load_persona_from_dict(data)
    assert any(
        "email_provider" in err.get("msg", "") or "sms_api" in err.get("msg", "")
        for err in exc_info.value.errors
    )


def test_invalid_hashtag_rejected() -> None:
    data = _example_dict()
    data["seed_behavior"]["watch_hashtags"] = ["#ok", "with spaces"]
    with pytest.raises(PersonaValidationError):
        load_persona_from_dict(data)
