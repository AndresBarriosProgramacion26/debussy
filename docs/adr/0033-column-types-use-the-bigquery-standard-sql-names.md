# ADR-0033: Column types use the BigQuery Standard SQL names

- **Status**: Superseded by [ADR-0036](0036-column-types-follow-iso-sql.md)
- **Date**: 2026-12-16 (behavior since [#76](https://github.com/debussy-labs/debussy/pull/76))

**Context.** The table contract (`core/contracts/table.py`) describes columns with BigQuery Standard SQL types (`STRING`, `INT64`, `RECORD`...), modes (`NULLABLE`, `REQUIRED`, `REPEATED`) and `policy_tags`. The pandas engine and the DuckDB and Actian warehouses translate from these names. The contract was extracted from 1.x, which ran only on BigQuery.

**Decision.** For 2.0, the BigQuery Standard SQL type names are the contract's vocabulary, documented as such; each warehouse maps them to its own types. Before a second cloud warehouse lands (Snowflake, Databricks), decide whether to keep this vocabulary or define a neutral one, in a record that supersedes this one.

**Consequences.** Existing table schemas keep working. A new warehouse needs a type map; `policy_tags` has no meaning outside BigQuery; each warehouse must document what it does with them.

**References.** [#76](https://github.com/debussy-labs/debussy/pull/76); architecture review 2026-12-16, finding 11.
