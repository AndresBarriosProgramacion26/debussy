# ADR-0029: More orchestrators: Prefect, then Dagster, then Kestra

- **Status**: Proposed
- **Date**: 2026-12-03

**Context.** [ADR-0008](0008-motifs-emit-named-actions-orchestrators-implement-them.md) makes new orchestrators a matter of implementing actions.

**Decision.** After 2.0, add Prefect, then Dagster, then Kestra. Kestra runs each task through the CLI (`debussy run --only <task> --resume <summary>`, with the summary in shared storage). Bonobo is not targeted. Airflow-only pipeline keys (`catchup`, `default_args`) are reviewed when the second orchestrator lands.

**Consequences.** The local orchestrator stays minimal ([ADR-0010](0010-a-local-orchestrator-and-a-cli-without-a-scheduler.md)).
