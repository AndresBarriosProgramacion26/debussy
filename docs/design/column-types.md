# Column types

Spec of [ADR-0036](../adr/0036-column-types-follow-iso-sql.md) (Proposed). When it ships, this content moves to `docs/contract.md` ("Column types", after "Pipeline files") and the wiki.

Table definitions declare their type system at the root:

```yaml
type_system: iso
fields:
  - {name: id, data_type: BIGINT, constraint: REQUIRED}
  - {name: price, data_type: DECIMAL(10, 2)}
  - {name: created_at, data_type: TIMESTAMP WITH TIME ZONE}
```

A table definition without `type_system` is read as `bigquery`, with a deprecation warning, until 3.0, where the default becomes `iso`. `debussy migrate` rewrites a definition to `iso`. The `synthetic_to_rdbms` pipeline type ([ADR-0035](../adr/0035-synthetic-data-generation-writes-to-the-source-deterministic-per-data-interval.md)), new in 2.0, declares its columns in its movements and takes ISO types only.

## ISO types (`type_system: iso`)

The predefined types of ISO/IEC 9075-2 (SQL:2016 and SQL:2023), case-insensitive:

| Type | Abbreviations |
|---|---|
| `CHARACTER(n)`, `CHARACTER VARYING(n)`, `CHARACTER LARGE OBJECT` | `CHAR(n)`, `VARCHAR(n)`, `CLOB` |
| `BINARY(n)`, `BINARY VARYING(n)`, `BINARY LARGE OBJECT` | `VARBINARY(n)`, `BLOB` |
| `SMALLINT`, `INTEGER`, `BIGINT` | `INT` |
| `NUMERIC(p, s)`, `DECIMAL(p, s)` | `DEC(p, s)` |
| `REAL`, `DOUBLE PRECISION`, `FLOAT(p)` | |
| `BOOLEAN` | |
| `DATE`, `TIME(p)`, `TIMESTAMP(p)`, `TIMESTAMP(p) WITH TIME ZONE` | `... WITHOUT TIME ZONE` |
| `INTERVAL <qualifier>` | |
| `JSON` | |
| `ROW(name type, ...)` (or `fields`), `<type> ARRAY` (or mode `REPEATED`) | |

Debussy's choices where ISO leaves them to the implementation, or has no type:

- `VARCHAR` and `VARBINARY` without a length are unbounded, as in PostgreSQL.
- Bare `NUMERIC`/`DECIMAL` is `(38, 9)`.
- Fractional seconds default to microseconds (`(6)`).
- A provider may declare extension types it supports natively, such as `GEOGRAPHY` on BigQuery; they are valid only with that warehouse.

## BigQuery types (`type_system: bigquery`)

The vocabulary of Debussy 1.x and 2.0 release candidates, with BigQuery's meanings: `STRING`, `BYTES`, `INT64`/`INTEGER`, `FLOAT64`/`FLOAT`, `NUMERIC`, `BIGNUMERIC`, `BOOL`/`BOOLEAN`, `DATE`, `TIME`, `DATETIME`, `TIMESTAMP` (an instant), `JSON`, `GEOGRAPHY`, `RECORD`/`STRUCT`.

## Mappings

| ISO | BigQuery | DuckDB | Actian | `debussy migrate` rewrites to it from |
|---|---|---|---|---|
| `CHAR(n)`, `VARCHAR(n)` | `STRING` (`maxLength`) | `VARCHAR` | `VARCHAR(n)` | |
| `VARCHAR`, `CLOB` | `STRING` | `VARCHAR` | `VARCHAR(<max>)` | `STRING` (to `VARCHAR`) |
| `BINARY(n)`, `VARBINARY[(n)]`, `BLOB` | `BYTES` | `BLOB` | `VARBYTE` | `BYTES` (to `VARBINARY`) |
| `SMALLINT`, `INTEGER`, `BIGINT` | `INT64` | same | same | `INT64`, `INTEGER` (to `BIGINT`) |
| `DECIMAL(p, s)`, p ≤ 38 | `NUMERIC` / `BIGNUMERIC` (`precision`, `scale`) | `DECIMAL(p, s)` | `DECIMAL(p, s)` | `NUMERIC` (to `NUMERIC(38, 9)`) |
| `DECIMAL(p, s)`, p > 38 | `BIGNUMERIC` | fails | fails | `BIGNUMERIC` (to `NUMERIC(76, 38)`) |
| `REAL`, `DOUBLE PRECISION`, `FLOAT(p)` | `FLOAT64` | `DOUBLE` | `FLOAT8` | `FLOAT64`, `FLOAT` (to `DOUBLE PRECISION`) |
| `BOOLEAN` | `BOOL` | `BOOLEAN` | `BOOLEAN` | `BOOL` |
| `DATE` | `DATE` | `DATE` | `ANSIDATE` | |
| `TIME` | `TIME` | `TIME` | `TIME` | |
| `TIMESTAMP` | `DATETIME` | `TIMESTAMP` | `TIMESTAMP` | `DATETIME` |
| `TIMESTAMP WITH TIME ZONE` | `TIMESTAMP` | `TIMESTAMPTZ` | `TIMESTAMP WITH TIME ZONE` | `TIMESTAMP` |
| `INTERVAL` | `INTERVAL` | `INTERVAL` | `INTERVAL` | |
| `JSON` | `JSON` | `JSON` | `VARCHAR(<max>)` | |
| `ROW` | `RECORD` | `STRUCT` | fails | `RECORD`, `STRUCT` (to `ROW`) |
| `ARRAY` | mode `REPEATED` | `<type>[]` | fails | |

`TIME WITH TIME ZONE`, `DECFLOAT`, `MULTISET`, nested arrays and fractional seconds finer than microseconds have no BigQuery equivalent and fail at validation. The databases of the registry (MySQL, PostgreSQL, SQL Server, SQLite, Ingres) document their mappings in their provider modules.
