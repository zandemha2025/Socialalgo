# socialalgo

Persona-driven TikTok/Instagram audit agent for marketing research.
Each persona owns its own browser context + account and logs everything the algorithm serves it, so you can answer questions like "what content gets prioritized for our target customer?"

The full design — runtime, capture, lifecycle, UI, milestones — lives in the plan at `/root/.claude/plans/can-we-create-an-proud-sutherland.md`. Read that first.

## Status

**M1 — skeleton.** Persona schema + loader + CLI validator + Alembic baseline + docker-compose for Postgres/MinIO. No runner, no provisioning, no LLM yet — those land in M2+.

## Layout

```
personas/                       # YAML persona definitions
fingerprint-profiles/           # curated browser fingerprints (M3+)
src/socialalgo/
  cli.py                        # `socialalgo` entrypoint
  personas/                     # Pydantic schema + YAML loader
  storage/                      # DB config + Alembic migrations
infra/Dockerfile.controlplane   # control-plane / worker image
docker-compose.yml              # Postgres + MinIO + controlplane
alembic.ini
pyproject.toml
```

## Quick start

```bash
# Install in editable mode
pip install -e ".[dev]"

# Validate the example persona
socialalgo personas validate personas/f18-24-fashion.yaml

# Bring up Postgres + MinIO
cp .env.example .env
docker compose up -d postgres minio

# Apply migrations (baseline is empty — real tables land in later milestones)
alembic upgrade head
```

## Tests

```bash
pytest
```

## Caveats

This tool automates account creation and engagement on TikTok and Instagram, both of which prohibit it in their ToS. v1 is research-grade and assumes you have legal sign-off for audit-style work. See the plan's "Critical caveats" section before deploying anything.
