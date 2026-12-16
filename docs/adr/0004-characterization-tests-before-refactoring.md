# ADR-0004: Characterization tests before refactoring

- **Status**: Accepted
- **Date**: 2026-11-27 (Phase 0)

**Context.** The refactor touches every layer of the code. Without tests that pin down what the framework produces, a change in behavior would go unnoticed.

**Decision.** Before refactoring, capture snapshot tests of the DAGs and plans the examples produce. A refactor PR must keep the snapshots unchanged, or explain each change in its description.

**Consequences.** Refactors are reviewable by their snapshot diff. Version bumps regenerate a few snapshots (the Spark job URI contains the version).
