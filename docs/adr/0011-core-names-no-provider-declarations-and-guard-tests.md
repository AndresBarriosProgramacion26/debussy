# ADR-0011: Core names no provider: declarations and guard tests

- **Status**: Accepted
- **Date**: 2026-12-07/08

**Context.** A framework that claims to be cloud-agnostic drifts back to one cloud when core code mentions BigQuery or `gs://` "just this once".

**Decision.** Core contains no provider, cloud or warehouse names. Each provider package declares what it offers (`WAREHOUSES`, `LOCAL_ACTIONS`, `AIRFLOW`, `SCAFFOLD`, `STORAGE_SCHEMES`, `FILE_SYSTEMS`, `SPARK_RUNNERS`, `SECRET_STORES`, `EXTRAS`...), listed in `PROVIDER_PACKAGES`, and core reads the declarations. Two guard tests enforce it: `tests/test_provider_registry.py` fails when `core`, `orchestrator`, `pipeline` or the neutral provider packages (`routing`, `connections`) import a provider package, and when `core` or the neutral packages name a provider in a string. Code that must pick the local provider calls `debussy.provider.local()` instead of importing `nocloud`. Providers are grouped by kind: `cloud/`, `platform/`, `transfer/`, plus `routing/` and `connections/`.

**Consequences.** Adding a cloud or a warehouse touches only its own package. Declarations are an extra indirection contributors must learn (wiki "Where to add things").

**Known gap (architecture review, 2026-12-16).** `cli/` and `engine/` are outside both tests: the CLI imports `nocloud` directly (`cli/__init__.py`, `cli/pipelines.py`), and `engine/` names `ingres` and points at the Actian package by string. Follow-up: add `cli` to the import test using `provider.local()`, and extend the name test to `engine` and `orchestrator` once [ADR-0030](0030-new-databases-through-a-registry-in-2-1.md)'s registry removes the database names from them.

**References.** [#76](https://github.com/debussy-labs/debussy/pull/76), [#78](https://github.com/debussy-labs/debussy/pull/78), [#92](https://github.com/debussy-labs/debussy/pull/92); `tests/test_provider_registry.py`.
