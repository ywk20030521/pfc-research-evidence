# Versioning

Three independent version axes must not be conflated:

1. **Skill package version** — `MAJOR.MINOR.PATCH`, tag prefix `v`. Current: `0.1.0`.
2. **Schema version** — `SCHEMA_VERSION` in `scripts/pfc_re/contracts.py`. Current: `1.0.0`.
3. **Object version** — the `version` field on every object, incremented by
   `ResearchLedger.update()`, with read-only history.

A Skill upgrade may require a schema migration, but must never silently
rewrite historical objects. Use `register_migration(from_version, to_version, fn)`
and record the migration in `CHANGELOG.md`.

No public tag or GitHub Release has been created for version `0.1.0`.
