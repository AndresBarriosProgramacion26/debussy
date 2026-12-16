# ADR-0024: Actian as a first-class source and warehouse

- **Status**: Accepted
- **Date**: 2026-12-11

**Context.** The project wanted an Actian product in 2.0 to prove that a warehouse outside the big clouds fits the warehouse contract.

**Decision.** Support Actian Ingres as a source (ODBC locally, JDBC for Spark) and Actian Data Platform as a warehouse (`warehouse: actian`), loading through external tables `USING SPARK` and `INSERT ... SELECT`. The provider lives under `provider/platform/actian`. dbt on Actian is out of scope for 2.0.

**Consequences.** Validates [ADR-0011](0011-core-names-no-provider-declarations-and-guard-tests.md)/0012 with a non-cloud warehouse. CI cannot run Ingres (the image needs a license), so it is tested by hand before releases.

**References.** [#91](https://github.com/debussy-labs/debussy/pull/91), [#93](https://github.com/debussy-labs/debussy/pull/93), [#120](https://github.com/debussy-labs/debussy/pull/120).
