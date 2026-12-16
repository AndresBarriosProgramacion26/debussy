# Reverse ETL from BigQuery to SQLite

The same round trip as [`duckdb_to_sqlite`](../duckdb_to_sqlite), with BigQuery
as the warehouse: the
[`sqlite_sakila_ingestion`](../../data_ingestion/sqlite_sakila_ingestion)
loads `film_actor` from the SQLite sakila database into BigQuery, and this
pipeline sends the number of films per actor back to SQLite, in the table
`reverse_etl.films_per_actor`.

The pipeline (`reverse_etl_warehouse_to_rdbms`, `destination_type: sqlite`):

1. Writes the query result to the `reverse_etl` dataset (partitioned by
   `execution_date`), replacing the run date's partition, so a rerun does not
   duplicate rows.
2. Copies the run's rows to a table in the `temp` dataset and exports it to
   Parquet files in the `reverse_etl_bucket`.
3. Loads the files into `reverse_etl.films_per_actor` (`storage.to_rdbms`).
   SQLite has no schemas, so Debussy writes the `reverse_etl` schema to the
   file `reverse_etl.db` next to the connection's file. The table is created on
   the first run; a table with a primary key gets its rows replaced by key.

[`bigquery_to_sqlite_spark`](../bigquery_to_sqlite_spark) is the same pipeline
with the Spark load engine (`pip install -e ".[gcp,spark]"` and Java).

Run it after the ingestion, from the repository root, with an environment YAML
that points to your project, datasets and bucket (see
`examples/environment.yaml`) and Google Cloud credentials
(`debussy.provider.cloud.gcp.credentials`):

```bash
pip install -e ".[gcp]"

mkdir -p .debussy/local/data/sources
python -c "import sqlite3, sys; sqlite3.connect(sys.argv[1]).executescript(open(sys.argv[2]).read())" \
  .debussy/local/data/sources/sakila.db examples/data_ingestion/sqlite_sakila_ingestion/sakila.sql
export SQLITE_SAKILA_CONNECTION='{"path": ".debussy/local/data/sources/sakila.db"}'
export DEBUSSY__CONNECTION__SQLITE_REVERSE_ETL='{"type": "sqlite", "path": ".debussy/local/data/sources/sakila.db"}'

debussy run examples/data_ingestion/sqlite_sakila_ingestion/composition.yaml \
  --env my-environment.yaml --logical-date 2006-02-15 --data-interval-end 2006-02-16
debussy run examples/reverse_etl/bigquery_to_sqlite/composition.yaml \
  --env my-environment.yaml --logical-date 2022-01-01

python -c "import sqlite3; print(sqlite3.connect('.debussy/local/data/sources/reverse_etl.db').execute('SELECT * FROM films_per_actor').fetchall())"
```

On Airflow, `sqlite_reverse_etl` is an Airflow connection of type `sqlite`
whose host is the database file, and the task writes with the provider's
`SqliteHook` (install `apache-airflow-providers-sqlite`).
