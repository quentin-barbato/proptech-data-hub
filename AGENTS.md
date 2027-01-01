# Engineering guidelines

Build a reproducible owner consolidation and migration demo using fictional data. Read README.md and docs/architecture.md before changing data flows.

## Ownership and scope

- Keep business writes in the two legacy schemas. Never write back from the hub or target.
- Keep one PostgreSQL instance. Ask the human owner before changing scope, architecture, identity rules or source authority.
- Separate matching from attribute selection. Never auto-merge ambiguous identities or silently replace valid values with invalid ones.
- Preserve source keys, rule identifiers and selection reasons. Keep uncertain rules explicit until approved.

## Engineering and verification

- Use English in the repository. Use uv for Python dependencies, Ruff for formatting and linting, and pytest for tests. Report unavailable commands.
- Use parameterized SQL for values, schema-qualified tables and explicit transaction boundaries. Keep credentials outside version control.
- Test deterministic cases with small synthetic fixtures. Verify persistence, rollback, replay and reconciliation against PostgreSQL when touching pipelines.
- Report actual commands, results, skipped checks and residual risks. Distinguish planned capabilities from observed results.

## Supervised workflow

Work on a short-lived branch linked to an issue. Agree on acceptance criteria before implementation. Use focused conventional commits and update affected docs. Record structural decisions in docs/decisions.

The coordinator selects specialists as needed. Assign implementation to data_engineer, independent tests to data_quality_engineer, business rules to data_governance and architecture analysis to data_architect. Request independent code_reviewer feedback before merging implementation changes. Keep write scopes separate. Role instructions describe responsibilities and rely on session permissions.

A change is ready for human review when acceptance criteria are checked, relevant tests have run, review findings are addressed or disclosed and documentation reflects actual behavior. Never approve your own work or merge without explicit human validation.
