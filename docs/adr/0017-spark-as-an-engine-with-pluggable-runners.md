# ADR-0017: Spark as an engine with pluggable runners

- **Status**: Accepted
- **Date**: 2026-12-08

**Context.** Large extractions and loads need Spark, but 1.x hard-coded Dataproc and kept PySpark scripts in examples.

**Decision.** Spark is an engine with neutral actions (`spark.start`, `spark.submit`, `spark.stop`). Runners are declared by providers (`local`, `dataproc`, `dataproc_serverless`; EMR planned) and chosen in `engines.spark.runner`. Job files ship in the package and `env create` uploads them to the artifact bucket under the version. JDBC drivers are declared in `engine.packages` and checked by SHA-256 ([ADR-0026](0026-safe-by-default-read-only-extraction-checked-downloads-locked-dependencies.md)).

**Consequences.** The same pipeline runs Spark locally in CI and on Dataproc. Each runner adds start/stop semantics to maintain.

**References.** [#79](https://github.com/debussy-labs/debussy/pull/79), [#80](https://github.com/debussy-labs/debussy/pull/80), [#84](https://github.com/debussy-labs/debussy/pull/84).
