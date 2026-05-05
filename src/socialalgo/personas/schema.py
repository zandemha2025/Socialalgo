"""Persona schema (Pydantic v2).

Mirrors the YAML shape documented in the plan. Combines three layers:
- demographic profile (signup data),
- scripted seed behavior (cold-start),
- runtime policy + LLM decider (post-warmup).

Plus lifecycle config: provisioning, warmup, ban policy, session schedule.
"""

from __future__ import annotations

import re
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

# Identifiers like "f18_24_fashion_us" — lowercase letters, digits, underscores.
PersonaId = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{2,63}$")]

# ISO-3166-ish two-letter country code, uppercase.
CountryCode = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]

Gender = Literal["female", "male", "nonbinary", "unspecified"]

Platform = Literal["tiktok", "instagram"]

EngagementAction = Literal["like", "follow", "save", "comment"]

WarmupMode = Literal[
    "passive_browse",
    "light_engagement",
    "seed_behavior",
    "full_policy",
]

BanResponse = Literal["replace", "retire", "manual_review"]


class StrictModel(BaseModel):
    """Reject unknown keys so persona YAMLs don't silently drift from the schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Location(StrictModel):
    country: CountryCode
    city: str = Field(min_length=1, max_length=80)


class Profile(StrictModel):
    display_name: str = Field(min_length=1, max_length=80)
    bio: str = Field(default="", max_length=300)
    age: int = Field(ge=18, le=99)
    gender: Gender = "unspecified"
    location: Location
    interests: list[str] = Field(default_factory=list, max_length=20)


class Provisioning(StrictModel):
    proxy_pool: str = Field(min_length=1)
    fingerprint_profile: str = Field(min_length=1)
    email_provider: str | None = None
    sms_api: str | None = None

    @model_validator(mode="after")
    def _at_least_one_signup_channel(self) -> Provisioning:
        if not self.email_provider and not self.sms_api:
            raise ValueError(
                "provisioning must declare at least one of email_provider or sms_api"
            )
        return self


class SeedBehavior(StrictModel):
    follow_creators: list[str] = Field(default_factory=list, max_length=200)
    search_queries: list[str] = Field(default_factory=list, max_length=200)
    watch_hashtags: list[str] = Field(default_factory=list, max_length=200)
    initial_likes: int = Field(default=0, ge=0, le=200)

    @field_validator("watch_hashtags")
    @classmethod
    def _hashtags_well_formed(cls, v: list[str]) -> list[str]:
        for tag in v:
            if not re.fullmatch(r"#?[A-Za-z0-9_]{1,80}", tag):
                raise ValueError(f"invalid hashtag: {tag!r}")
        return v


class WarmupStage(StrictModel):
    day: str = Field(pattern=r"^\d+(-\d+|\+)?$")
    mode: WarmupMode
    sessions_per_day: int | None = Field(default=None, ge=0, le=24)
    duration_min: int | None = Field(default=None, ge=1, le=240)
    max_likes: int | None = Field(default=None, ge=0, le=100)


class Warmup(StrictModel):
    stages: list[WarmupStage] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def _final_stage_is_full_policy(self) -> Warmup:
        if self.stages[-1].mode != "full_policy":
            raise ValueError("warmup.stages must end with mode=full_policy")
        return self


class DwellSpec(StrictModel):
    mean_s: float = Field(ge=0, le=600)
    std: float = Field(ge=0, le=600)


class RateLimits(StrictModel):
    likes_per_hour: int = Field(default=6, ge=0, le=120)
    follows_per_day: int = Field(default=8, ge=0, le=200)
    comments_per_day: int = Field(default=2, ge=0, le=50)
    saves_per_day: int = Field(default=10, ge=0, le=200)


class CommentPolicy(StrictModel):
    only_on_followed_creators: bool = True
    banned_topics: list[str] = Field(default_factory=list, max_length=50)
    max_chars: int = Field(default=80, ge=1, le=500)
    style_guide: str = Field(default="", max_length=500)


class RuntimePolicy(StrictModel):
    dwell_distribution: dict[str, DwellSpec] = Field(default_factory=dict)
    enabled_actions: list[EngagementAction] = Field(default_factory=list, max_length=4)
    hard_filters: list[str] = Field(default_factory=list, max_length=20)
    rate_limits: RateLimits = Field(default_factory=RateLimits)
    comment_policy: CommentPolicy | None = None

    @model_validator(mode="after")
    def _comments_require_policy(self) -> RuntimePolicy:
        if "comment" in self.enabled_actions and self.comment_policy is None:
            raise ValueError(
                "runtime_policy.comment_policy is required when 'comment' is enabled"
            )
        return self


class LLMDecider(StrictModel):
    enabled: bool = True
    model: str = Field(default="claude-sonnet-4-6")
    system_prompt: str = Field(min_length=1, max_length=8000)
    cache_persona_prompt: bool = True


class SessionSchedule(StrictModel):
    cadence: str = Field(min_length=1, max_length=80)
    duration_min: int = Field(ge=1, le=240)


class BanPolicy(StrictModel):
    on_ban: BanResponse = "replace"
    max_replacements_per_month: int = Field(default=4, ge=0, le=50)


class Persona(StrictModel):
    id: PersonaId
    platforms: list[Platform] = Field(default_factory=lambda: ["tiktok", "instagram"], min_length=1)
    profile: Profile
    provisioning: Provisioning
    seed_behavior: SeedBehavior = Field(default_factory=SeedBehavior)
    warmup: Warmup
    runtime_policy: RuntimePolicy
    llm_decider: LLMDecider
    session_schedule: SessionSchedule
    ban_policy: BanPolicy = Field(default_factory=BanPolicy)
