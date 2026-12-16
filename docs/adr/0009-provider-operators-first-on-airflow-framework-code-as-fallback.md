# ADR-0009: Provider operators first on Airflow, framework code as fallback

- **Status**: Accepted
- **Date**: 2026-12-04

**Context.** An Airflow implementation can either use the official provider operators and hooks, or wrap Debussy's own Python in a `PythonOperator`. The second is easier but hides work from the Airflow UI, logs and connections.

**Decision.** On Airflow, implement actions with provider operators and hooks whenever possible. A generic `DebussyActionOperator` running framework code is a fallback, used with a warning when the provider package is missing or a setting forces it. The local orchestrator uses plain Python functions. In each provider package, only `airflow.py` imports Airflow, and the package lists it in its `AIRFLOW` declaration.

**Consequences.** Airflow users get native operators and connections. Every action may need two implementations (Airflow and local).

**Known gap (architecture review, 2026-12-16).** `provider/platform/actian/data_platform/sql.py` imports `airflow.sdk` lazily to read an Airflow connection. `tests/test_core_imports.py` does not see it, because the import is late and guarded by `try`. Follow-up: move that read into an Actian `airflow.py` declared in `AIRFLOW`.

**References.** [#71](https://github.com/debussy-labs/debussy/pull/71)-[#75](https://github.com/debussy-labs/debussy/pull/75).
