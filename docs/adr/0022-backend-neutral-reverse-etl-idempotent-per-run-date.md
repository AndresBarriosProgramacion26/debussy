# ADR-0022: Backend-neutral reverse ETL, idempotent per run date

- **Status**: Accepted
- **Date**: 2026-12-03 (neutrality), 2026-12-12 (idempotency)

**Context.** 1.x reverse ETL went from BigQuery to MySQL through Airflow only. Large tables did not fit in memory, and rerunning a date duplicated rows.

**Decision.** Reverse ETL is a neutral composition (`reverse_etl_warehouse_to_rdbms`, `..._to_storage`) whose `destination_type` names the database. Loads go in batches (sharded Parquet export, upsert and commit per batch) or through Spark (JDBC to a staging table, then MERGE). The reverse ETL query truncates the logical date's partition before writing, so a rerun replaces data instead of appending it. A destination without a primary key still receives inserts (documented).

**Consequences.** Reverse ETL works with any warehouse and supported database, on Airflow and locally. Destinations should declare a primary key.

**References.** [#71](https://github.com/debussy-labs/debussy/pull/71)-[#74](https://github.com/debussy-labs/debussy/pull/74), [#83](https://github.com/debussy-labs/debussy/pull/83), [#84](https://github.com/debussy-labs/debussy/pull/84), [#93](https://github.com/debussy-labs/debussy/pull/93).
