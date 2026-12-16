# Reverse ETL from the Actian warehouse to SQLite

The same round trip as [`duckdb_to_sqlite`](../duckdb_to_sqlite), with the
Actian Data Platform Warehouse (or the Actian Analytics Engine) as the
warehouse: the
[`sqlite_sakila_ingestion`](../../data_ingestion/sqlite_sakila_ingestion)
loads `film_actor` from the SQLite sakila database into Actian, and this
pipeline sends the number of films per actor back to SQLite, in the table
`reverse_etl.films_per_actor`.

The pipeline (`reverse_etl_warehouse_to_rdbms`, `destination_type: sqlite`):

1. Writes the query result to the reverse ETL schema, partitioned by
   `execution_date`, replacing the run date's partition, so a rerun does not
   duplicate rows. The SQL is Actian's dialect (`CURRENT_TIMESTAMP`), and
   names tables `<dataset>.<table>`: the warehouse reads them from the
   connection user's schema, where `debussy_raw.sqlite_sakila_film_actor` is
   `"<user>"."raw__sqlite_sakila_film_actor"` (see "The Actian warehouse" in
   `docs/local.md`).
2. Copies the run's rows to the temp schema and exports them to Parquet files
   in the `reverse_etl_bucket`, with the storage's credentials.
3. Loads the files into `reverse_etl.films_per_actor` (`storage.to_rdbms`),
   in the file `reverse_etl.db` next to the connection's file.

[`actian_to_sqlite_spark`](../actian_to_sqlite_spark) is the same pipeline
with the Spark load engine (the `spark` extra and Java).

The ingestion runs from a copy whose raw vault folders have no `:` or space
(the `sed` below): Actian reads the files through Hadoop, which cannot open
such a path (see "The Actian warehouse" in `docs/local.md`).

It needs an environment with `warehouse: {type: actian, connection_id: ...}`
(see `examples/environment_actian.yaml` and "The Actian warehouse" in
`docs/local.md`), the warehouse's connection in
`DEBUSSY__CONNECTION__<ID>`, and the ingestion run first with that
environment:

```bash
pip install -e ".[gcp,actian-jdbc]"

mkdir -p .debussy/local/data/sources
python -c "import sqlite3, sys; sqlite3.connect(sys.argv[1]).executescript(open(sys.argv[2]).read())" \
  .debussy/local/data/sources/sakila.db examples/data_ingestion/sqlite_sakila_ingestion/sakila.sql
export SQLITE_SAKILA_CONNECTION='{"path": ".debussy/local/data/sources/sakila.db"}'
export DEBUSSY__CONNECTION__SQLITE_REVERSE_ETL='{"type": "sqlite", "path": ".debussy/local/data/sources/sakila.db"}'

sed -e "/_ts_/s/\${SQLITE_SAKILA_WINDOW_START}/data_interval_start.strftime('%Y-%m-%dT%H-%M-%S')/" \
  -e "/_ts_/s/\${SQLITE_SAKILA_WINDOW_END}/data_interval_end.strftime('%Y-%m-%dT%H-%M-%S')/" \
  -e "s/%Y-%m-%d %H:%M:%S/%Y-%m-%dT%H-%M-%S/g" \
  examples/data_ingestion/sqlite_sakila_ingestion/composition.yaml \
  > examples/data_ingestion/sqlite_sakila_ingestion/composition_actian.yaml
debussy run examples/data_ingestion/sqlite_sakila_ingestion/composition_actian.yaml \
  --env my-actian-environment.yaml --logical-date 2006-02-15 --data-interval-end 2006-02-16
debussy run examples/reverse_etl/actian_to_sqlite/composition.yaml \
  --env my-actian-environment.yaml --logical-date 2022-01-01

python -c "import sqlite3; print(sqlite3.connect('.debussy/local/data/sources/reverse_etl.db').execute('SELECT * FROM films_per_actor').fetchall())"
```

On Airflow, the Actian actions run in the task (`DebussyActionOperator`), and
`sqlite_reverse_etl` is an Airflow connection of type `sqlite` whose host is
the database file (install `apache-airflow-providers-sqlite`).
