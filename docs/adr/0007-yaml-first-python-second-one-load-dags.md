# ADR-0007: YAML first, Python second, one `load_dags`

- **Status**: Accepted
- **Date**: Phase 1 (2026-11)

**Context.** 1.x exposed per-pipeline helpers (`airflow_easy_setup`) and expected users to write Python. Most pipelines only differ in configuration.

**Decision.** YAML is the primary interface for pipelines; the Python API remains for custom compositions. A single generic `load_dags` builds every Airflow DAG from a pipeline folder.

**Consequences.** A DAG file is two lines. Validation of YAML (`debussy validate`) becomes part of the CLI.
