# ADR-0010: A local orchestrator and a CLI, without a scheduler

- **Status**: Accepted
- **Date**: Phase 3 (2026-11/12)

**Context.** Requiring Airflow to try, test or run a pipeline is a high entry cost, and CI cannot run Airflow for every change.

**Decision.** Ship a local orchestrator and the `debussy` CLI (`init`, `env`, `plan`, `validate`, `run`, `migrate`). `debussy run` executes a pipeline in-process, with partial reprocessing (`--only`, `--from`, `--resume`). The local orchestrator has **no scheduler**: scheduling is delegated to cron, a Kubernetes CronJob or a cloud scheduler.

**Consequences.** Pipelines run on a laptop and in CI with DuckDB and SQLite. Building a scheduler (and its state, retries, UI) is explicitly out of scope; that is what Airflow and the planned orchestrators are for.

**References.** [#78](https://github.com/debussy-labs/debussy/pull/78), [#126](https://github.com/debussy-labs/debussy/pull/126); `docs/local.md`, `docs/quickstart.md`.
