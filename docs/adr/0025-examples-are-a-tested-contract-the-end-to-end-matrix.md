# ADR-0025: Examples are a tested contract; the end-to-end matrix

- **Status**: Accepted
- **Date**: 2026-12-11/12

**Context.** Examples that are not run rot, and users copy them first.

**Decision.** Every example is run by tests. `tests/e2e/matrix.py` runs source x warehouse x engine x orchestrator x flow cases (ids `e2e_<orch>_<engine>_<flow>_<from>_<to>`), configured by variable names in `~/.debussy-e2e.toml`, never secrets. The no-cloud cases run in CI.

**Consequences.** Renaming an example is a breaking change for the matrix. Cloud cases depend on manual runs before releases.

**References.** [#93](https://github.com/debussy-labs/debussy/pull/93); `docs/testing.md`.
