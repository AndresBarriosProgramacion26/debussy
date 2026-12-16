# ADR-0014: An opinionated layer model: TRACER

- **Status**: Accepted
- **Date**: 2026-12-07

**Context.** Data platforms that let each pipeline pick its own layers end up with inconsistent storage. Market methods (Data Vault, dimensional modeling, medallion architecture) agree on separating raw, cleaned and modeled data.

**Decision.** Debussy is opinionated: the environment declares the **TRACER** layers (Transient, Raw, Clean, Enhanced, Reverse ETL) with explicit key names, even layers that no current template uses. Layer names and key names differ on purpose, keeping the terms data teams already use for the datasets:

| TRACER layer | Keys |
|---|---|
| Transient | `landing_bucket` |
| Raw | `raw_vault_bucket`, `raw_dataset` |
| Clean | `trusted_dataset` |
| Enhanced | `refined_dataset` |
| Reverse ETL | `reverse_etl_dataset`, `temp_dataset`, `reverse_etl_bucket` |

 The raw layer keeps history in an open file format (Parquet) and loads truncate the run window's partition. `raw_vault_dataset` and the unused external-table MERGE phrase were removed; deduplication belongs to the Clean layer.

**Consequences.** Every pipeline writes to predictable places. Teams with another layer model must map it to TRACER.

**References.** [#77](https://github.com/debussy-labs/debussy/pull/77); wiki "Environment and data layers", "Why Debussy".
