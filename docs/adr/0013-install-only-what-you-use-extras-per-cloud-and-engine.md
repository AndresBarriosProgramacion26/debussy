# ADR-0013: Install only what you use: extras per cloud and engine

- **Status**: Accepted
- **Date**: Phase 2 (2026-11)

**Context.** Installing every cloud SDK and Airflow provider to run one pipeline makes installs slow and conflict-prone.

**Decision.** The base install has no cloud SDK and no orchestrator. Extras add them per cloud and orchestrator (`gcp`, `airflow-gcp`, `aws`, `azure`, `nocloud` with DuckDB, database drivers, `spark`, `dbt`...). When a library is missing, the error names the extra to install.

**Consequences.** Small installs; the extras matrix must be tested (CI job "Minimal install", "Core without Airflow").

**References.** [#78](https://github.com/debussy-labs/debussy/pull/78); README "Installation".
