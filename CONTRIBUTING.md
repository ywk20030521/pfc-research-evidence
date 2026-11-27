# Contributing

Contributions must preserve the four-Skill boundary: RE-Skill owns verification,
Evidence, Finding and research feedback. It must not run PFC, render charts,
clean data or orchestrate users.

## Before proposing a change

- Read `SKILL.md`, `references/skill_boundaries.md` and `references/data_contract.md`.
- Read `references/technical_report_v0.2.md` for the current honest capability baseline.
- Keep status tokens accurate: `TESTED` does not mean `REAL_ENV_VERIFIED`.
- Never replace missing evidence with a `PASS` result.

## Development

```bash
python -m unittest discover -s tests -v
```

All 29 contract tests must pass. Changes to schemas require a migration entry
and a version note in `CHANGELOG.md`.

## Pull requests

- Use the PR template and select the affected PR-RE stage.
- Describe validation commands and their output.
- State explicitly if real PFC verification was not performed.
- Do not attach proprietary model or experimental data.
