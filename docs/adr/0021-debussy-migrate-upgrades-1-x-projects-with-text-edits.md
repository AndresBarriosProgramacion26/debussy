# ADR-0021: `debussy migrate` upgrades 1.x projects with text edits

- **Status**: Accepted
- **Date**: 2026-12-09/10

**Context.** Users upgrading from 1.x must rename keys, composition types and environment variables in many files.

**Decision.** `debussy migrate PATH [--write|--check|--diff|--dags-folder]` rewrites 1.x YAML, DAG files and the flat environment layout straight to the current 2.0 format. It edits text instead of re-serializing YAML, so comments and formatting survive. Fixtures come from tag `v1.2.0`, with names scrubbed.

**Consequences.** Upgrades are reviewable diffs. Each new key rename must also extend `migrate`. The migration code is transitional and has the highest complexity in the package (`cli/migrate/pipelines.py`): it is frozen behind the fixtures in `tests/migrate/fixtures`, not refactored, and is removed in 3.0 together with the deprecated keys of [ADR-0020](0020-neutral-yaml-keys-old-keys-deprecated-until-3-0.md).

**References.** [#89](https://github.com/debussy-labs/debussy/pull/89), [#90](https://github.com/debussy-labs/debussy/pull/90), [#94](https://github.com/debussy-labs/debussy/pull/94); `docs/migration.md`.
