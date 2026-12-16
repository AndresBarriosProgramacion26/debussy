# ADR-0002: Freeze 1.x and start a 2.0 line for Airflow 3

- **Status**: Accepted
- **Date**: 2026-11-27

**Context.** Debussy 1.x (`debussy_concert`, `debussy_airflow`) was written for Airflow 2 and Google Cloud, with the orchestrator, the cloud and the pipeline logic tied together. Airflow 3 changed the APIs it relied on. Patching 1.x in place would keep the coupling.

**Decision.** Freeze 1.x (tag `v1.2.0`) for Airflow 2 users. Start 2.0 as a new major line on Airflow 3.4+ and Python 3.11+, refactored incrementally behind characterization tests ([ADR-0004](0004-characterization-tests-before-refactoring.md)) rather than rewritten from scratch.

**Consequences.** 2.0 can break the 1.x interface, with a migration guide (`docs/migration.md`) and a migration command ([ADR-0021](0021-debussy-migrate-upgrades-1-x-projects-with-text-edits.md)). 1.x receives no new features.

**References.** Tag `v1.2.0`; `docs/migration.md`.
