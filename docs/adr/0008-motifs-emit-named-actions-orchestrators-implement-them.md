# ADR-0008: Motifs emit named actions; orchestrators implement them

- **Status**: Accepted
- **Date**: 2026-12-04 (pattern started in Phase 2)

**Context.** In 1.x, motifs built Airflow operators directly, so the pipeline logic could not run anywhere else.

**Decision.** Core defines a neutral task contract (task spec, action registry, capabilities). A motif emits a **named action** with plain string parameters (for example `warehouse.query`, `rdbms.to_storage`, `storage.to_rdbms`, `spark.submit`). Each orchestrator registers its implementation of each action.

**Consequences.** The same pipeline runs on Airflow and locally, and new orchestrators only implement actions. Parameters must be serializable strings, which rules out passing live objects between steps.

**References.** [#71](https://github.com/debussy-labs/debussy/pull/71)-[#76](https://github.com/debussy-labs/debussy/pull/76).
