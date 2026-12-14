# User's Guide

This guide covers Debussy 2.0. It takes you from installation to a pipeline running on Airflow, or locally with [the `debussy` command](#the-debussy-command).

1. [Basic terms](#basic-terms)
2. [Installation](#installation)
3. [Environment definition](#environment-definition)
4. [Composition definition](#composition-definition)
5. [Table schema definition](#table-schema-definition)
6. [Deploying to Airflow](#deploying-to-airflow)
7. [The debussy command](#the-debussy-command)
8. [Upgrading from 1.x](#upgrading-from-1x)

Basic terms
===========

**Composition** is the highest-level unit of work in Debussy: an entire data pipeline (a [DAG](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html) in Airflow). In music theory, a [composition](https://en.wikipedia.org/wiki/Musical_composition) is an original piece of music; here is a [list of compositions by Claude Debussy](https://en.wikipedia.org/wiki/List_of_compositions_by_Claude_Debussy). Debussy compositions fall into three groups, by their goal: data ingestion, data transformation and reverse ETL.

**Movement** is a major part of a composition, responsible for a group of actions, such as the ingestion of one table from a relational database into the warehouse (`DataIngestionMovement`). In music theory, a [movement](https://en.wikipedia.org/wiki/Movement_(music)) is a self-contained part of a composition. On Airflow, a movement is a [task group](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html#taskgroups).

**Phrase** is a logical unit within a movement (for example `IngestionSourceToRawVaultStoragePhrase`). In music theory, a [phrase](https://en.wikipedia.org/wiki/Phrase_(music)) is "a unit of musical meter that has a complete musical sense of its own". On Airflow, a phrase is also a task group.

**Motif** is the smallest unit of work: one task, or a small set of cohesive tasks, that together do a single operation (for example a warehouse load). In music theory, a [motif](https://en.wikipedia.org/wiki/Motif_(music)) is "a short musical phrase, a salient recurring figure". A motif describes its work without naming an orchestrator, so the same pipeline runs on Airflow and with the local orchestrator.

Installation
============

Debussy needs Python 3.11.5 or later. To generate Airflow DAGs, it needs Apache Airflow 3.4 or later (below 4), which supports Python 3.11 to 3.14. Airflow can be local (`airflow standalone`, [Docker Compose](https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/index.html), [Astro CLI](https://github.com/astronomer/astro-cli)), self-hosted ([Kubernetes](https://airflow.apache.org/docs/helm-chart/stable/index.html)) or managed ([Cloud Composer 3](https://cloud.google.com/composer/docs/composer-3/create-environments) on Google Cloud, [Amazon MWAA](https://aws.amazon.com/managed-workflows-for-apache-airflow/) on AWS, [Astronomer](https://www.astronomer.io/) on any cloud; check that it offers Airflow 3.4).

Debussy is on [PyPI](https://pypi.org/project/debussy/). The base package (`pip install debussy`) has the core, the local orchestrator, the `debussy` command, pandas, pyarrow and SQLAlchemy. It has no cloud SDK and no Airflow: install the extras of your platform and pipelines.

| Extra | Adds | Use it for |
| --- | --- | --- |
| `airflow` | Apache Airflow 3.4+ and its standard and common SQL providers | Every pipeline that generates an Airflow DAG |
| `gcp`, `airflow-gcp` | The Google Cloud client libraries; with `airflow-gcp`, Airflow and its Google provider | A Google Cloud platform (Cloud Storage, BigQuery, Dataproc), locally or on Airflow |
| `aws`, `airflow-aws` | `boto3`; with `airflow-aws`, Airflow and its Amazon provider | An AWS platform (S3), and reverse ETL to S3 |
| `azure`, `airflow-azure` | The Azure Data Lake Storage and identity libraries; with `airflow-azure`, Airflow and its Microsoft Azure provider | An Azure platform (ADLS Gen2), and reverse ETL to Azure Blob Storage or ADLS |
| `nocloud` | `duckdb` | Running with no cloud: a local folder for storage and a DuckDB file for the warehouse |
| `actian`, `actian-jdbc` | `pyodbc` (with the Actian Client's ODBC driver), or `JPype1` (with Java) | The Actian warehouse and Ingres sources, over ODBC or JDBC |
| `spark` | `pyspark` (with Java 17 or 21) | The Spark engine's `local` runner |
| `dbt` | `dbt-bigquery` | dbt transformation pipelines |
| `mysql`, `postgresql`, `mssql` | The database driver (`PyMySQL`, `psycopg`, `pymssql`) | RDBMS sources ingested with pandas and reverse ETL destinations, locally and as the Airflow fallback |
| `airflow-mysql`, `airflow-postgresql`, `airflow-mssql` | `airflow`, the driver and the database's Airflow provider | The same databases on Airflow, through the provider's hook |
| `sftp`, `airflow-sftp` | `paramiko`; with `airflow-sftp`, Airflow and its SFTP provider | Reverse ETL to SFTP |

Typical installations:

```bash
pip install "debussy[airflow-gcp,dbt]"
pip install "debussy[airflow-gcp,airflow-mysql,airflow-sftp]"
pip install "debussy[airflow-aws,actian]"
pip install "debussy[gcp,mysql]"
pip install "debussy[nocloud]"
```

The first is Airflow (for example Cloud Composer) with Google Cloud and dbt pipelines, the second adds the reverse ETL destinations you use, the third is Airflow on AWS with the Actian warehouse, the fourth runs Google Cloud pipelines locally without Airflow, and the last runs locally with no cloud at all. On a managed Airflow, add `debussy` with its extras to the environment's PyPI packages.

Environment definition
======================

A pipeline starts with an environment file: the data platform's cloud, its warehouse, and where each layer of data lives. It is shared by all pipelines of the same Airflow instance unless one needs its own. Put it next to your pipelines, for example:

```
dags/
├── dags.py                 # the Debussy loader, see "Deploying to Airflow"
└── pipelines/
    ├── environment.yaml
    └── mysql_mydb_ingestion/
```

`debussy init` writes it, asking for each value with a default:

```bash
debussy init pipelines/environment.yaml --set project=my-gcp-project
```

```yaml
platform: {type: gcp, connection_id: google_cloud_debussy, project: my-gcp-project, region: us-central1, zone: us-central1-a}
warehouse: {type: bigquery}
layers:
  transient:   {landing_bucket: my-gcp-project-debussy/landing}
  raw:         {raw_vault_bucket: my-gcp-project-debussy/raw_vault, raw_dataset: debussy_raw}
  clean:       {trusted_dataset: debussy_trusted}
  enhanced:    {refined_dataset: debussy_refined}
  reverse_etl: {reverse_etl_dataset: debussy_reverse_etl, temp_dataset: debussy_temp, reverse_etl_bucket: my-gcp-project-debussy/reverse_etl}
```

`platform` is the cloud the data platform runs on (`gcp`, `aws` or `azure`): every bucket lives on it, so bucket values have no scheme. The warehouse is BigQuery (Google Cloud), Actian (any of the three) or DuckDB (no cloud). The layers follow the **TRACER** model (Transient, Raw, Clean, Enhanced, Reverse ETL). Pipelines read every key as `${DEBUSSY__<KEY>}` (`${DEBUSSY__PROJECT}`, `${DEBUSSY__RAW_DATASET}`...). `debussy env check` says which of its buckets and datasets exist, and `debussy env create` creates the missing ones after asking.

[Environment and data layers](Environment-and-data-layers) describes every key, the layers, other clouds (`providers`), the Spark engine settings, AWS, Azure and local examples, and how to upgrade a file from earlier layouts.

Composition definition
======================

With an environment in place, choose a composition type, or write a custom composition. The [examples](https://github.com/debussy-labs/debussy/tree/main/examples) have one or more pipelines of each type:

| `composition_type` | Pipeline | Example |
| --- | --- | --- |
| `bigquery_ingestion` | BigQuery query to the warehouse | [`bigquery_ingestion_incr`](https://github.com/debussy-labs/debussy/tree/main/examples/data_ingestion/bigquery_ingestion_incr) |
| `rdbms_ingestion` | Relational database to the warehouse | [`mysql_sakila_ingestion`](https://github.com/debussy-labs/debussy/tree/main/examples/data_ingestion/mysql_sakila_ingestion), [`postgresql_sakila_ingestion`](https://github.com/debussy-labs/debussy/tree/main/examples/data_ingestion/postgresql_sakila_ingestion), [`mssql_sakila_ingestion`](https://github.com/debussy-labs/debussy/tree/main/examples/data_ingestion/mssql_sakila_ingestion), [`sqlite_sakila_ingestion`](https://github.com/debussy-labs/debussy/tree/main/examples/data_ingestion/sqlite_sakila_ingestion), [`ingres_sakila_ingestion`](https://github.com/debussy-labs/debussy/tree/main/examples/data_ingestion/ingres_sakila_ingestion) |
| `dbt_transformation` | dbt project | [`sakila_transformation`](https://github.com/debussy-labs/debussy/tree/main/examples/data_transformation/sakila_transformation) |
| `reverse_etl_warehouse_to_rdbms` | Warehouse to a database (MySQL, PostgreSQL, SQL Server, SQLite) | [`bigquery_to_mysql`](https://github.com/debussy-labs/debussy/tree/main/examples/reverse_etl/bigquery_to_mysql), [`bigquery_to_sqlite`](https://github.com/debussy-labs/debussy/tree/main/examples/reverse_etl/bigquery_to_sqlite), [`actian_to_sqlite`](https://github.com/debussy-labs/debussy/tree/main/examples/reverse_etl/actian_to_sqlite), [`duckdb_to_sqlite`](https://github.com/debussy-labs/debussy/tree/main/examples/reverse_etl/duckdb_to_sqlite), and `_spark` variants |
| `reverse_etl_warehouse_to_storage` | Warehouse to files (Cloud Storage, S3, ADLS, Azure Blob Storage, SFTP, a local path) | [`bigquery_to_storage`](https://github.com/debussy-labs/debussy/tree/main/examples/reverse_etl/bigquery_to_storage) |

As an example, take an ingestion from a MySQL database, `mydb`, into the warehouse. Create a folder for the pipeline with its composition file and one schema file per table:

```
mysql_mydb_ingestion/
├── composition.yaml
└── table_schemas/
    └── mydb_user.yaml
```

There is no per-pipeline Python file: one loader file builds every pipeline (see [Deploying to Airflow](#deploying-to-airflow)).

### Common keys

Every composition file has:

- **composition_type**: the type of pipeline (table above). Only YAML files with this key become pipelines.
- **name**: the name of the composition.
- **pipeline**: the keys every orchestrator understands: `id`, `description`, `tags`, `schedule`, `timezone`, `start_date`, `end_date`, `max_active_runs`, `retries` and `retry_delay` (seconds). Settings of one orchestrator go under its name: `pipeline.airflow` takes `catchup`, `default_args` or any other DAG argument. On Airflow, the DAG id is `pipeline.id`.
- **movements**: one entry per table or file, with the keys of the pipeline type.
- **os_env_prefix** (optional): a prefix for the window variables. With `os_env_prefix: MYDB`, the YAML can use `${MYDB_WINDOW_START}` and `${MYDB_WINDOW_END}`, which render as the start and end of the run's data interval.
- `${DEBUSSY__PIPELINE_FOLDER}` is the folder of the YAML file itself, so a pipeline names its schema files and SQL files next to it.

### RDBMS ingestion

- **source**: `type` (`mysql`, `postgresql`, `mssql`, `sqlite`, `ingres`, or another SQLAlchemy database with pandas), `name` (the source system) and `connection`, where the connection to the source is, as a JSON object:

  | Value | Read from |
  | --- | --- |
  | `projects/<project>/secrets/<name>` | GCP Secret Manager, latest version |
  | `env:<VARIABLE>` | an environment variable |
  | `file:<path>` | a file |
  | a connection id | locally `DEBUSSY__CONNECTION__<ID>`; on Airflow, an Airflow connection |

  The object has `host`, `port`, `user`, `password`, and optionally `database` (default: `source.name`) and `driver`; or a SQLAlchemy `url`:

  ```json
  {"host": "XXX.XXX.XXX.XXX", "port": "3306", "user": "username", "password": "mypassword"}
  ```

  The pandas engine reads in a read-only session, so an extraction query that writes fails instead of changing the source (SQL Server has none: give its user only `SELECT`).

- **engine** (optional): `pandas` (the default) or `spark`.
  - **pandas** runs the extraction query with SQLAlchemy and pandas inside the task and writes one Parquet file to the raw vault. No cluster is needed, and the whole query result is held in memory.
  - **spark** runs Debussy's Spark job over JDBC. The environment's `engines.spark.runner` says where: `dataproc` or `dataproc_serverless` on Google Cloud, or `local` (`spark-submit` on the machine that runs the task, any platform). `engine: {type: spark, packages: [...], options: {...}}` adds the JDBC driver's Maven coordinate and the runner's settings. See [`composition_spark.yaml`](https://github.com/debussy-labs/debussy/blob/main/examples/data_ingestion/sqlite_sakila_ingestion/composition_spark.yaml) and the [local runs guide](https://github.com/debussy-labs/debussy/blob/main/docs/local.md#rdbms-ingestion-with-spark).
- **movements**: one entry per table, with `name`, `extraction_query`, `extract_connection_id`, `raw_table_definition` (the schema file) and `data_partitioning` (`storage_partition_schema`, the raw vault path, and `destination_partition`, the warehouse partition).

A complete composition file for our example, with the pandas engine:

```yaml
composition_type: rdbms_ingestion
os_env_prefix: MYSQL_MYDB
name: mysql_mydb_ingestion
source:
  type: mysql
  name: mydb
  connection: projects/${DEBUSSY__PROJECT}/secrets/mydb-secret
pipeline:
  id: mysql_mydb_ingestion
  description: MySQL ingestion for the mydb database.
  schedule: "@daily"
  max_active_runs: 1
  start_date: {year: 2026, month: 1, day: 1}
  tags: [framework:debussy, source:mydb, type:ingestion, load:incremental]
  airflow:
    catchup: true
    default_args: {owner: debussy}
movements:
  - name: user
    extraction_query: >
      SELECT id, name, updated
      FROM mydb.user
      WHERE updated >= '{{ ${MYSQL_MYDB_WINDOW_START} }}'
        AND updated <  '{{ ${MYSQL_MYDB_WINDOW_END} }}'
    extract_connection_id: google_cloud_debussy
    raw_table_definition: ${DEBUSSY__PIPELINE_FOLDER}/table_schemas/mydb_user.yaml
    data_partitioning:
      storage_partition_schema: >-
        _load_flag=incr/_ts_window_start={{ ${MYSQL_MYDB_WINDOW_START}
        }}/_ts_window_end={{ ${MYSQL_MYDB_WINDOW_END}
        }}/_ts_logical={{ logical_date.strftime('%Y-%m-%d %H:%M:%S%z')
        }}/_ts_ingestion={{ run_start.strftime('%Y-%m-%d %H:%M:%S%z') }}
      destination_partition: "{{ logical_date.strftime('%Y%m%d') }}"
```

Templates use Airflow 3 names: `logical_date`, `data_interval_start`, `data_interval_end`, `params`. Build raw vault paths with `run_start` (when the run started) rather than `dag_run.start_date`: clearing tasks of a finished run keeps the same path.

Transformation compositions have one movement per dbt project; see the [`sakila_transformation`](https://github.com/debussy-labs/debussy/tree/main/examples/data_transformation/sakila_transformation) example.

The keys of earlier versions (`dag_parameters` with `dag_id`; `ingestion_parameters`, `transformation_parameters` and `extraction_movements`; `extraction_engine`, `load_engine`, `spark_config` and `dataproc_config`; `source_type`, `source_name`, `source_connection` and `secret_manager_uri`; `gcs_partition_schema`) still work, with a deprecation warning, until 3.0. `debussy migrate` rewrites them.

### Reverse ETL

Each movement of a reverse ETL composition is one destination table or file. It runs `reverse_etl_query` into a table of the reverse ETL dataset (replacing the run date's partition, so a rerun does not duplicate rows), snapshots it with `extraction_query_from_temp` (written in the warehouse's SQL dialect, inline or as a path to a `.sql` file; `{reverse_etl_table_uri}` names the result table), exports the snapshot as a file (`output_config`, Parquet recommended), and delivers it:

- **destination_type**: a database (`mysql`, `postgresql`, `mssql` or `sqlserver`, `sqlite`), or storage (`gcs`, `s3`, `adls`, `azure_blob`, `sftp`, `local`).
- **destination_uri**: for a database, `<table>` or `<schema>.<table>`. The rows are upserted by the table's primary key (`MERGE` on SQL Server); a table without one gets plain inserts, and a missing table is created from the file's columns. SQLite has no schemas, so there `<schema>` is a file `<schema>.db` next to the database file, attached under that name and created on first use. For storage, the object or the folder.
- **destination_connection_id**: on Airflow an Airflow connection; locally `DEBUSSY__CONNECTION__<ID>`, a JSON object. It may also be a secret (`env:`, `file:`, Secret Manager), as `source.connection`.
- **batch_size** (optional): the rows per committed batch when loading a database (default 50000).

A database destination can also be loaded with Spark: `engine: {type: spark, packages: [<JDBC driver>]}` at the composition's top level writes a staging table over JDBC and merges it in one transaction (see [`duckdb_to_sqlite_spark`](https://github.com/debussy-labs/debussy/tree/main/examples/reverse_etl/duckdb_to_sqlite_spark)). Rerunning a logical date into a table without a primary key duplicates its rows. The [local runs guide](https://github.com/debussy-labs/debussy/blob/main/docs/local.md#reverse-etl-to-a-database) has every destination and its Airflow operator.

### Pipelines in Python

YAML is the documented interface, but a pipeline can also be built in Python, for example to generate one ingestion per table. Build the same config objects (`ConfigRdbmsDataIngestion` and friends, with `movements=`, `engine=` and `source=`) and pass them to the loader. See [`mysql_sakila_ingestion_yamless.py`](https://github.com/debussy-labs/debussy/blob/main/examples/data_ingestion/mysql_sakila_ingestion/mysql_sakila_ingestion_yamless.py).

Table schema definition
=======================

Each table to ingest needs a schema file, with [BigQuery data types](https://cloud.google.com/bigquery/docs/reference/standard-sql/data-types). The fields that start with an underscore are metadata that the ingestion fills in, used for partitioning and deduplication:

```yaml
fields:
  - name: id
    data_type: INT64
    description: ID of the user
  - name: name
    data_type: STRING
    description: Name of the user
  - name: updated
    data_type: TIMESTAMP
    description: The last time the user record was updated
  - name: _load_flag
    data_type: STRING
    description: incr = incremental data ingestion; full = full data ingestion
  - name: _ts_window_start
    data_type: TIMESTAMP
    description: Ingestion window start at source timezone
  - name: _ts_window_end
    data_type: TIMESTAMP
    description: Ingestion window end at source timezone
  - name: _ts_logical
    data_type: TIMESTAMP
    description: The run logical date
  - name: _ts_ingestion
    data_type: TIMESTAMP
    description: Clock time when the ingestion run started
  - name: _hash_key
    data_type: STRING
    description: An MD5 surrogate hash key used to uniquely identify each record of the source
partitioning:
  field: _ts_window_start
  type: time
  granularity: DAY
```

`_hash_key` is the MD5 of the row's non-null values, written as text and concatenated in column order. The pandas engine and the Spark job compute it the same way.

Deploying to Airflow
====================

Add one loader file to the Airflow DAGs folder. It builds one DAG per pipeline YAML under `pipelines_dir`:

```python
# dags/dags.py
from debussy.orchestrator.airflow import load_dags

load_dags(
    globals(),
    pipelines_dir="pipelines",
    environment_file="pipelines/environment.yaml",
)
```

Relative paths are resolved against Airflow's `dags_folder`. Pipelines built in Python go to the same loader: `load_dags(globals(), pipelines=[config])`. A pipeline that fails to build is logged and skipped, so the other DAGs still load; pass `strict=True` to raise instead, for example in CI.

Then upload the folder:

```
dags/
├── dags.py
└── pipelines/
    ├── environment.yaml
    └── mysql_mydb_ingestion/
```

The next time the scheduler parses the DAGs folder, Debussy generates the DAG, expanding the movements of the composition; each task's **Docs** tab says what it runs and where. On Airflow, the platform's `connection_id` and the other connection ids name Airflow connections, such as `google_cloud_debussy` (on Google Cloud, set `"use_legacy_sql": false` in its extra, which the Google provider reads). Each cloud action uses its provider's operator; when the provider is not installed, Debussy runs the action in the task with `DebussyActionOperator` and logs a warning naming the package. The environment must name a warehouse: a DAG without one fails to build. A DuckDB warehouse works on Airflow, with its actions run in the task, but a DuckDB file takes one writer at a time, so keep it for development.

The debussy command
===================

`debussy` (also `python -m debussy`) writes and checks the environment, and validates, plans and runs a pipeline with the **local orchestrator**: it builds the same tasks as the Airflow DAG, with the same ids and order, and runs them one after the other in the current process, without Airflow. It comes with the base install; add the extras your pipeline's tasks need (`gcp` for Google Cloud, `nocloud` to run with no cloud, a database driver for RDBMS ingestion).

Local runs suit development, CI, demos and small jobs. Scheduling, catchup and parallel tasks stay with Airflow. To run on a schedule without Airflow, call `debussy run` from cron, a systemd timer, a Kubernetes CronJob or Cloud Scheduler with a Cloud Run Job.

| Command | What it does | Changes data? |
| --- | --- | --- |
| [`debussy init`](#debussy-init) | Writes a new environment file, asking for its values | No |
| [`debussy env`](#debussy-env) | `check`: lists the environment's buckets and schemas and which exist; `create`: creates the missing ones, after asking | `create` only |
| [`debussy plan`](#debussy-plan) | Prints the tasks in the order they run | No |
| [`debussy validate`](#debussy-validate) | Loads the pipeline and checks that every task can run locally | No |
| [`debussy run`](#debussy-run) | Validates, then runs the tasks | Yes |

`debussy -h` (also `--help`, or `debussy` alone) lists the commands, `debussy <command> -h` lists a command's options, and `debussy -v` (`--version`) prints the installed version.

### debussy init

```bash
debussy init [FILE] [--set KEY=VALUE] [--no-input] [--force]
```

Writes a new environment file (default: `environment.yaml`). It asks for the platform (`gcp`, `aws`, `azure`, or `none` for local folders and DuckDB), the cloud's project or account, region and connection, the warehouse, a base location for the buckets and each layer's bucket or dataset, with a default for each: press Enter to accept it. `--set` answers a question ahead (`--set project=my-project`, `--set platform=none`, `--set base=/data`), `--no-input` takes the defaults for the rest, and `--force` overwrites an existing file. See [Environment and data layers](Environment-and-data-layers).

### debussy env

```bash
debussy env check
debussy env create [--yes]
```

`check` lists each bucket the environment names once, with the keys that use it, and the warehouse schema of each layer, with its state: `ok`, `missing`, or `unknown` with the reason (no credentials, no permission). `create` lists the missing ones, asks, and creates them in the platform's project and region; `--yes` skips the question. Nothing that exists is changed or deleted. A local path is a folder; on DuckDB a schema is created in the warehouse file. Both exit with 1 while something is missing or unknown.

### Choosing the pipeline

Every command takes the pipeline as its first argument:

- **A YAML file** with a `composition_type` key, such as `pipelines/mysql_mydb_ingestion/composition.yaml`.
- **A pipeline defined in Python**, as `path/to/file.py:name` or `package.module:name`, where `name` is a config object (for example a `ConfigRdbmsDataIngestion`) or a `(config, composition class)` pair.

Two options shared by every command say how to load it:

| Option | Meaning | Default |
| --- | --- | --- |
| `--env FILE` | The environment YAML | `$DEBUSSY_ENVIRONMENT_FILE`, else the nearest `environment.yaml` (or `.yml`) next to the pipeline or in a parent folder (`debussy env` starts from the current folder) |
| `--root DIR` | The folder `${DEBUSSY__DAGS_FOLDER}` stands for in the YAML (the Airflow DAGs folder) | `$DEBUSSY__DAGS_FOLDER`, else the current directory |

Exit codes, the same for every command: **0** the pipeline is valid or the run succeeded, **1** it is not valid or the run failed, **2** a usage or loading error (a missing file, a YAML error, a missing dependency).

### debussy validate

```bash
debussy validate pipelines/mysql_mydb_ingestion/composition.yaml
```

Loads the pipeline, builds its tasks with the local orchestrator and checks that each one can run here: every named action (such as `warehouse.load`) has a local implementation, and the orchestrator has every capability a task needs. Nothing runs and no data is touched, so it is safe in CI or in a pre-commit hook.

```text
sqlite_sakila_ingestion: valid, 8 tasks can run locally
```

When a task cannot run locally, it names the task and the reason, and exits with 1:

```text
sakila_transformation: 1 problem(s), it cannot run locally:
  TransformationMovement.WarehouseTransformationPhrase.dbt_run: no local implementation of action 'dbt.run'
```

A loading error (exit code 2) means the pipeline could not be built at all, for example a missing file, a YAML error or an environment in the flat layout of earlier versions.

### debussy plan

```bash
debussy plan pipelines/mysql_mydb_ingestion/composition.yaml
debussy plan pipelines/mysql_mydb_ingestion/composition.yaml --json
```

Prints the tasks in the order they run, without running them: each task's id, its action (a named action in brackets, or the Python function it calls) and the tasks it waits for. Use it to see what a pipeline does, or to find the task ids for `--only` and `--from`.

```text
Pipeline sqlite_sakila_ingestion: 8 tasks
1. DataIngestionMovement_film_actor.StartPhrase.StartMotif.begin_dag  [debussy.begin]
2. DataIngestionMovement_film_actor.StartPhrase.StartMotif.log_input  [debussy.core.lifecycle.log_input]  (after 1)
3. DataIngestionMovement_film_actor.CreateOrUpdateRawTablePhrase.CreateTableMotif.create_empty_table  [warehouse.create_table]  (after 2)
...
6. DataIngestionMovement_film_actor.IngestionSourceToRawVaultStoragePhrase.PandasExportRdbmsTableToStorageMotif.rdbms_to_raw_vault  [rdbms.to_storage]  (after 5)
7. DataIngestionMovement_film_actor.RawVaultStorageLoadToDataWarehouseRawPhrase.load_raw_vault_to_raw_table  [warehouse.load]  (after 6)
8. DataIngestionMovement_film_actor.EndPhrase.EndMotif  [debussy.noop]  (after 7)
```

Task ids follow the semantic model: `<movement>.<phrase>.<motif>.<task>`, the same ids as in Airflow. `--json` prints the whole graph instead (groups, tasks with their params, and edges), for scripts and tools.

### debussy run

```bash
debussy run pipelines/mysql_mydb_ingestion/composition.yaml \
  --logical-date 2026-01-01 --data-interval-end 2026-01-02
```

Validates the pipeline, then runs its tasks in order. It refuses to start (exit code 1) when `validate` would report a problem.

**The run's dates and parameters** fill the templates of the YAML, with Airflow's names:

| Option | Meaning | Default |
| --- | --- | --- |
| `--logical-date DATE` | The date the run is for (`logical_date`), in ISO format | Now, in UTC |
| `--data-interval-start DATE` | `data_interval_start` | The logical date |
| `--data-interval-end DATE` | `data_interval_end`, and the end of `${<PREFIX>_WINDOW_END}` | The logical date |
| `--param KEY=VALUE` | A run parameter, `{{ params.KEY }}`; numbers and `true`/`false` are typed. Repeatable | None |
| `--run-id ID` | `run_id` | `local__<start time>` |

Set `--data-interval-end` for incremental pipelines: with the default, the window from the logical date to the interval end is empty. Templates also get `run_start` (when the run started; also `dag_run.start_date`), `ts_nodash`, `ti.xcom_pull(task_ids=...)` and the other names the examples use.

**How it runs.** A task's return value is passed on to later tasks (`ti.xcom_pull` by task id). A failed task is retried as many times as its `retries` say, with `--retry-delay SECONDS` between attempts. After the first failure no other task runs, except cleanup tasks marked `always_run` (such as deleting a Dataproc cluster). Logs are `key=value` lines on stderr; `-q` keeps only warnings and errors.

**The run summary.** Every run writes a JSON summary to `.debussy/local/runs/<pipeline>/<run id>.json` (the local home, `DEBUSSY__LOCAL__HOME` moves it) (or `--summary FILE`): the run's dates, `run_start`, params, and each task's state, attempts, times, result and error. The last line of the output says where:

```text
sqlite_sakila_ingestion: success (8 success). Summary: .debussy/local/runs/sqlite_sakila_ingestion/local__2026-12-03T18-35-32.323063-00-00.json
```

**Partial reprocessing** reruns part of a pipeline:

| Option | Meaning |
| --- | --- |
| `--only TASK` | Run only the matching tasks; the others are skipped. A task id or a pattern such as `'*.LoadMotif.*'`. Repeatable |
| `--from TASK` | Run the matching tasks and every task after them. Repeatable |
| `--resume SUMMARY` | Continue an earlier run from its summary: the same dates, `run_start`, run id and params, with the earlier results kept, so the rerun writes to the same partitions. Without `--only` or `--from`, it reruns the tasks that did not succeed. The summary is updated in place, unless `--summary` is given |

```bash
debussy run pipeline.yaml --only '*.rdbms_to_raw_vault' --logical-date 2026-01-01 --data-interval-end 2026-01-02
debussy run pipeline.yaml --resume .debussy/local/runs/mysql_mydb_ingestion/<run id>.json
```

**Where the data goes.** The `warehouse.*` tasks run on the environment's warehouse (BigQuery, Actian or a DuckDB file), with the credentials described below. Without a warehouse in the environment, a local run uses DuckDB in the local home (`.debussy/local/data/warehouse.duckdb`, and `.debussy/local/data/storage` as the storage root), with a warning. Three options run any pipeline with no cloud (they need the `nocloud` extra):

| Option | Meaning |
| --- | --- |
| `--local` | Run in the local home: `--storage-root .debussy/local/data/storage --warehouse .debussy/local/data/warehouse.duckdb`, unless those are given |
| `--storage-root DIR` | Read and write `<scheme>://<bucket>/<path>` as `DIR/<bucket>/<path>` (sets `DEBUSSY__NOCLOUD__STORAGE_ROOT`) |
| `--warehouse FILE` | Run the warehouse actions on this DuckDB file, whatever the environment's warehouse. A table `<catalog>.<schema>.<table>` is the DuckDB table `<schema>.<table>` (sets `DEBUSSY__NOCLOUD__WAREHOUSE`) |

The [`sqlite_sakila_ingestion`](https://github.com/debussy-labs/debussy/tree/main/examples/data_ingestion/sqlite_sakila_ingestion) example walks through it, from SQLite to Parquet files in a folder to DuckDB, and [`duckdb_to_sqlite`](https://github.com/debussy-labs/debussy/tree/main/examples/reverse_etl/duckdb_to_sqlite) takes the result back to SQLite with a reverse ETL:

```bash
python -c "import sqlite3, sys; sqlite3.connect(sys.argv[1]).executescript(open(sys.argv[2]).read())" sakila.db examples/data_ingestion/sqlite_sakila_ingestion/sakila.sql
export SQLITE_SAKILA_CONNECTION='{"path": "sakila.db"}'
export DEBUSSY__CONNECTION__SQLITE_REVERSE_ETL='{"type": "sqlite", "path": "sakila.db"}'
debussy run examples/data_ingestion/sqlite_sakila_ingestion/composition.yaml --local --logical-date 2006-02-15 --data-interval-end 2006-02-16
debussy run examples/reverse_etl/duckdb_to_sqlite/composition.yaml --local --logical-date 2022-01-01
```

The second run writes the table `films_per_actor` to `reverse_etl.db`, next to `sakila.db`.

### Credentials

Locally, a connection id selects the credentials, read from a variable named after it in upper case, holding a JSON object:

| Connection of | Variable | Keys | Without it |
| --- | --- | --- | --- |
| a Google Cloud platform | `DEBUSSY__GCP__<ID>` | `project`, `key_path` (a service account key file), `location` | Application Default Credentials (`gcloud auth application-default login`) |
| an AWS platform or provider | `DEBUSSY__AWS__<ID>` | `aws_access_key_id`, `aws_secret_access_key`, `aws_session_token`, `profile_name`, `region_name`, `endpoint_url` | the default chain (profile, role) |
| an Azure platform or provider | `DEBUSSY__AZURE__<ID>` | `account_key`, `sas_token`, or `tenant_id`, `client_id` and `client_secret` | `DefaultAzureCredential` (`az login`, a managed identity) |
| a database, SFTP, the Actian warehouse | `DEBUSSY__CONNECTION__<ID>` | the database's keys (`host`, `port`, `user`, `password`, `database`...) | none |

```bash
export DEBUSSY__GCP__GOOGLE_CLOUD_DEBUSSY='{"project": "my-project", "key_path": "~/keys/debussy.json"}'
```

Source connections can also be secrets (`source.connection`: Secret Manager, `env:` or `file:`), as on Airflow. On Airflow, every connection id is an Airflow connection.

### What runs only on Airflow today

`debussy validate` names the tasks the local orchestrator cannot run:

- dbt transformations (`dbt.run`).
- Reverse ETL to Azure Blob Storage (`destination_type: azure_blob`).
- The BigQuery ingestion examples, whose source is a BigQuery query, need BigQuery.

The [local runs guide](https://github.com/debussy-labs/debussy/blob/main/docs/local.md) in the repository has the same reference, kept next to the code.

Upgrading from 1.x
==================

Debussy 2.0 renames the package (`debussy_concert` becomes `debussy`, and the environment variable prefix becomes `DEBUSSY__`), needs Airflow 3.4+, replaces the per-pipeline DAG files and `airflow_easy_setup` with `load_dags`, moves Airflow, the clouds, dbt and the database drivers into extras, and groups the environment file by platform, warehouse and layer. `debussy_airflow` is no longer needed.

`debussy migrate <dags folder>` shows what changes, and `--write` applies it: it adds `composition_type` and `os_env_prefix` to each composition YAML, rewrites the 1.x keys (`dag_parameters`, the movements, source and engine keys, `gcs_partition_schema`), renames the Airflow 2 template names, converts the environment file, and replaces the `airflow_easy_setup` files with one `load_dags` file. It lists what is left by hand. Follow the [migration guide](https://github.com/debussy-labs/debussy/blob/main/docs/migration.md), and see the [changelog](https://github.com/debussy-labs/debussy/blob/main/CHANGELOG.md) for every change.
