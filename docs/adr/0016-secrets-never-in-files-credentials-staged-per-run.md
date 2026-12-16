# ADR-0016: Secrets never in files; credentials staged per run

- **Status**: Accepted
- **Date**: 2026-12-08

**Context.** Spark jobs and Airflow tasks need database credentials. Putting them in YAML, job arguments or a Secret Manager dependency inside jobs ties jobs to one cloud and leaks secrets into logs.

**Decision.** Secrets never live in pipeline or environment files; they are referenced (`env:`, `file:`, an Airflow connection id or a secret manager). For Spark, a task writes a temporary credentials JSON to `{staging_bucket}/debussy/credentials/...`, the job reads it, and an always-run task deletes it; `env create` adds a lifecycle rule as a second guard. On Airflow, resolved secrets become temporary `AIRFLOW_CONN_*` connections. Locally, secret properties go through an environment variable, not a file.

**Consequences.** Jobs stay cloud-neutral. A failed run can leave a credentials file for up to a day (lifecycle rule).

**References.** [#73](https://github.com/debussy-labs/debussy/pull/73), [#79](https://github.com/debussy-labs/debussy/pull/79), [#94](https://github.com/debussy-labs/debussy/pull/94); `SECURITY.md`.
