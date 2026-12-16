# ADR-0018: pandas is the in-process default engine, without settings

- **Status**: Accepted
- **Date**: 2026-12-09

**Context.** A Spark-like `engines.pandas` section was proposed for symmetry.

**Decision.** pandas is the default engine and runs in-process; it has no `engines` entry. Its options are process-global, so tuning (for example batch size) belongs to the pipeline movement, not the environment.

**Consequences.** The environment stays small. Per-movement settings such as `batch_size` (default 50,000) carry the tuning.

**References.** [#81](https://github.com/debussy-labs/debussy/pull/81), [#83](https://github.com/debussy-labs/debussy/pull/83).
