# ADR-0020: Neutral YAML keys; old keys deprecated until 3.0

- **Status**: Accepted
- **Date**: 2026-12-09/10

**Context.** 1.x YAML used Airflow and BigQuery words (`dag_parameters`, `dag_id`, `extraction_engine`, `dataproc_config`, `ingestion_parameters`).

**Decision.** Pipelines use neutral keys: `pipeline:` with `id`, `description`, `tags`, `schedule`, `timezone`, `start_date`, `retries`...; orchestrator-only settings under `pipeline.airflow:`; `movements`; `engine: {type, runner, options, packages}` (short form `engine: spark`); `source: {type, name, connection}`. Old keys remain accepted with a `DebussyDeprecationWarning` until 3.0.

**Consequences.** Pipelines read the same for every orchestrator. Two spellings coexist until 3.0.

**References.** [#89](https://github.com/debussy-labs/debussy/pull/89), [#90](https://github.com/debussy-labs/debussy/pull/90).
