# ADR-0012: A neutral warehouse contract

- **Status**: Accepted
- **Date**: 2026-12-07

**Context.** 1.x was built on BigQuery: motif names, write modes and the "lakehouse" naming all assumed it.

**Decision.** Core keeps only a warehouse contract: `warehouse.*` actions (create table, load, query, extract...), neutral `write_mode`/`create_mode`, and tables named `<catalog>.<schema>.<table>`. BigQuery, DuckDB and Actian implement it in their provider packages. Motifs that emit neutral actions have neutral names; "lakehouse" becomes "warehouse". When no warehouse is configured, local runs use DuckDB with one warning. Column types in the table contract are not neutral yet: see [ADR-0033](0033-column-types-use-the-bigquery-standard-sql-names.md).

**Consequences.** Any warehouse can be added as a provider. Warehouse-specific SQL (for example BigQuery `EXPORT DATA`) stays in motifs whose names say so.

**References.** [#76](https://github.com/debussy-labs/debussy/pull/76).
