<img src="https://raw.githubusercontent.com/debussy-labs/debussy/main/docs/images/debussy_logo.png" width="200" height="200" alt="Debussy logo" />

## Debussy

1. [What is Debussy?](#what-is-debussy)
2. [What is Debussy for?](#what-is-debussy-for)
3. [How does Debussy work?](#how-does-debussy-work)
4. [Where to go next](#where-to-go-next)

> These pages describe **Debussy 2.0**: the `debussy` package on PyPI, for Python 3.11.5+ and Airflow 3.4+. The frozen 1.x line (`debussy_concert` and `debussy_airflow`, for Airflow 2) stays on the `1.x` branch. To upgrade, see the [migration guide](https://github.com/debussy-labs/debussy/blob/main/docs/migration.md).

## What is Debussy?

With the rise of modern data platforms, much time has been spent on tech stacks and new approaches such as the data lakehouse, data mesh and reverse ETL. Even so, data pipelines remain a partially solved problem. Data engineers still struggle to integrate different tools, and they reinvent the wheel each time a new pipeline is needed.

Debussy is a free, open-source, low-code data engineering framework. It is opinionated, easy to use and extensible, and it follows the best practices of object-oriented design and of each underlying tool.

## What is Debussy for?

Debussy generates data pipelines from templates. You describe a pipeline in YAML (or in Python), and Debussy builds it for the orchestrator you run, with data architecture best practices built in.

Debussy keeps three things apart, so a pipeline is written once and runs with any combination your installation supports:

| Axis | Question it answers | Today | Planned |
| --- | --- | --- | --- |
| **Orchestrator** | Who schedules and runs the tasks? | Apache Airflow 3.4+, and a local orchestrator behind the `debussy` command | Prefect, Dagster, Kestra |
| **Engine** | Who processes the data inside a task? | pandas (the default), Spark (on Dataproc or local `spark-submit`), dbt | EMR, polars, Apache Beam |
| **Provider** | Where are the data and the credentials? | Google Cloud, AWS and Azure as the data platform (Cloud Storage, S3, ADLS Gen2), "no cloud" (local folders), the Actian Data Platform, databases and SFTP | Snowflake, Databricks, more databases (Oracle, DB2, Informix) |

The **platform** (the cloud the buckets live on) and the **warehouse** the tables, loads and queries run on (BigQuery, Actian or DuckDB) are choices of the [environment](Environment-and-data-layers), so the same pipeline runs on BigQuery on Google Cloud, on Actian on AWS or Azure, and on DuckDB on a laptop.

Debussy ships three types of pipelines:

- **Data ingestion**: from BigQuery or a relational database to the warehouse, with pandas or Spark. MySQL, PostgreSQL, SQL Server, SQLite and Ingres (Actian X, Vector, the Actian Data Platform) are tested; other SQLAlchemy databases run on pandas.
- **Data transformation**: dbt projects.
- **Reverse ETL**: from the warehouse back to a database (MySQL, PostgreSQL, SQL Server, SQLite; with pandas, in batches, or with Spark) or to files (Cloud Storage, S3, ADLS, SFTP, a local path; Azure Blob Storage on Airflow).

### History of Debussy

Debussy evolved out of data engineering work that the Dotz Big Data team began in 2019. In 2021 it matured with new features and an extensive refactoring, and it became the way every data team at Dotz built pipelines, with a dramatic improvement in delivery time and cost.

Debussy 2.0 renames the project to `debussy`, moves to Airflow 3, makes Airflow and every cloud SDK optional, adds a local orchestrator that runs pipelines without Airflow, makes the cloud and the warehouse choices of the environment instead of always Google Cloud and BigQuery, and adds the Spark engine, Actian and `debussy migrate` for 1.x pipelines.

### Why "Debussy"?

A tribute to [Claude Debussy](https://en.wikipedia.org/wiki/Claude_Debussy), the French composer, seen as the first Impressionist composer and among the most influential composers of the late 19th and early 20th centuries. The framework acts as a composer: it generates (composes) data pipelines, called compositions, from templates.

## How does Debussy work?

### Philosophy

Debussy persists¹ the data after each step, so it favours ELT (extract, load, transform) over ETL. It is opinionated about where the data lives: the **TRACER** layer model (Transient, Raw, Clean, Enhanced, Reverse ETL), which every environment declares. [Environment and data layers](Environment-and-data-layers) describes each layer and its keys.

- **Data ingestion** extracts the source data and writes it, unchanged, to the **raw vault** (the storage side of the Raw layer) as Parquet each time it is loaded (duplicating data when needed). Only the adjustments the Parquet format requires are made. The files are then loaded into the **raw tables** in the warehouse, without the duplicated processing (the data may still have duplicates). Every row gets metadata columns: the load window, the logical date, the ingestion time and an MD5 `_hash_key` of the row.
- **Reverse ETL** extracts data from the warehouse into the reverse ETL dataset, where it is persisted after the transformations. It is then written to storage in the format closest to what the destination receives: the CSV file sent to an SFTP server, the JSON body of a REST call, or the SQL that inserts the records into another database.
- **Data transformation** runs dbt projects (`dbt-bigquery`), which build the Clean and Enhanced layers.

¹ Persisted data can be discarded later. For example, after 6 months it can move to cheaper storage, and after 2 years it can be removed from a layer.

### Semantic model

Debussy borrows its vocabulary from music, so the structure of a pipeline is easy to reason about:

| Concept | In music | In Debussy |
| --- | --- | --- |
| **Composition** | A complete piece | A whole pipeline (a DAG in Airflow) |
| **Movement** | A self-contained section of a piece | A major part of a pipeline, such as the ingestion of one table (a task group in Airflow) |
| **Phrase** | A unit with a complete sense of its own | A logical step of a movement, such as source to raw vault (a task group in Airflow) |
| **Motif** | A short recurring idea | The smallest unit: one task, or a few cohesive tasks, doing one operation, such as a warehouse load |

Motifs describe their work as orchestrator-neutral tasks: a Python callable, or a named action such as `warehouse.load`. Each orchestrator decides how to run them, and the environment's warehouse decides what a `warehouse.*` action runs on. The Airflow orchestrator turns them into operators; the local orchestrator runs them in-process.

### Architecture

The diagram shows how a pipeline goes from its config to running tasks. Each orchestrator turns the motifs' named actions into its own tasks, the engine processes the data inside a task, and the provider is where the data and the credentials are:

```mermaid
flowchart TB
    config["Pipeline config<br/>YAML or Python"]
    env["Environment<br/>platform, warehouse, TRACER layers"]

    subgraph core["Core"]
        model["Semantic model<br/>composition → movement → phrase → motif<br/>no orchestrator, engine or cloud code"]
        actions["Named actions with plain params<br/>warehouse.create_table, warehouse.load,<br/>warehouse.query, warehouse.extract,<br/>rdbms.to_storage, storage.to_rdbms, storage.to_storage..."]
        model --> actions
    end

    subgraph airflow["Orchestrator: Airflow"]
        provider_op["Provider operators<br/>BigQuery, Dataproc, storage transfers,<br/>declared by each provider in its airflow.py"]
        own_op["Debussy operators on provider hooks<br/>RdbmsToStorage, StorageToRdbms, StorageToStorage"]
        fallback["DebussyActionOperator<br/>fallback when a provider is missing or declares<br/>no operators (DuckDB, Actian): runs the local function in the task"]
    end

    subgraph local["Orchestrator: local"]
        local_fn["debussy run<br/>calls plain Python functions<br/>from the providers and engines"]
    end

    subgraph runtime["Inside each task"]
    direction LR
    subgraph engines["Engine"]
        pandas["pandas<br/>RDBMS extraction (default)<br/>and reverse ETL loads"]
        spark["Spark<br/>RDBMS extraction and loads<br/>Dataproc or local spark-submit"]
        dbt["dbt<br/>transformations"]
    end

    subgraph providers["Provider"]
        warehouses["Warehouses<br/>BigQuery, Actian, DuckDB"]
        clouds["Platforms<br/>Google Cloud, AWS, Azure:<br/>storage, credentials, Spark runners"]
        nocloud["No cloud<br/>a local folder for storage"]
        files["Other clouds and SFTP<br/>reverse ETL destinations"]
        dbs["Databases<br/>MySQL, PostgreSQL, SQL Server,<br/>SQLite, Ingres"]
    end
    end

    config --> model
    env --> model
    actions --> airflow
    actions --> local
    fallback -.-> local_fn
    airflow --> runtime
    local --> runtime
```

Not every combination exists yet: dbt runs on Airflow only, Azure Blob Storage is an Airflow-only destination, Spark runs on Dataproc or locally (EMR is next), and DuckDB on Airflow runs in the task with the fallback operator, so keep it for development (see the [local runs guide](https://github.com/debussy-labs/debussy/blob/main/docs/local.md)).

Debussy 2.0 is a single package, [`debussy`](https://github.com/debussy-labs/debussy). The former `debussy_airflow` library is no longer needed: its operators and hooks now live in `debussy.orchestrator.airflow` and in the Airflow side of each provider. The core imports no orchestrator, engine or cloud SDK, and the orchestrators and pipelines import no provider package: each provider declares what it offers, and the orchestrators read those declarations. Each orchestrator, cloud and database driver is an [extra](User's-Guide#installation), so you install only what your platform uses.

#### What lives where

```
debussy/
├── __init__.py
├── __main__.py         # python -m debussy
├── cli/                # the debussy command: init, env, plan, validate, run
│   │                   # (pipelines.py, environment.py)
│   └── migrate/        #   debussy migrate: 1.x pipelines, DAG files and environment
├── core/               # imports no orchestrator, engine or cloud SDK
│   ├── model/          #   the semantic model: composition, movement, phrase, motif
│   ├── contracts/      #   what orchestrators and providers implement:
│   │   ├── tasks/      #     TaskSpec, RunContext, ActionRegistry, each task's doc_md
│   │   ├── actions/    #     the named actions and their params: warehouse, spark,
│   │   │               #     storage, rdbms, credentials, dbt
│   │   ├── table.py    #     the neutral table definition the warehouse actions take
│   │   └── workflow.py #     the workflow service an orchestrator implements, build_workflow
│   ├── config/         #   the pipeline (pipeline.py, the YAML shape in shape.py), the
│   │   │               #   composition config, finding and loading pipeline YAML
│   │   └── environment/ #  platform, providers, warehouse, TRACER layers and engines;
│   │                   #   earlier layouts (migration.py); debussy init (scaffold.py)
│   ├── deprecation.py  #   the warning of old keys and names, until 3.0
│   ├── lifecycle.py    #   the start and end of every pipeline (debussy.begin, debussy.noop)
│   └── local.py        #   the local home (.debussy/local)
├── engine/             # processing engines
│   ├── pandas/         #   runs inside the task (base install): RDBMS extraction to
│   │                   #   Parquet, and files loaded into databases by the reverse ETL
│   └── spark/          #   the Spark jobs a runner runs (Dataproc, local spark-submit),
│                       #   JDBC URLs and drivers; declares engines.spark and its questions
├── orchestrator/       # where the pipelines run
│   ├── airflow/        #   no cloud-specific code (extra: airflow); load_dags
│   │   ├── dag/        #     how a pipeline becomes a DAG: service, loader, run_dates, arguments
│   │   ├── tasks/      #     how a TaskSpec becomes an operator: build, actions (the
│   │   │               #     action table), fallback (DebussyActionOperator)
│   │   └── operators/  #     Debussy's own operators: lifecycle, rdbms, staging, storage,
│   │                   #     credentials, connections, storages, dbt
│   └── local/          #   in-process runs, used by the debussy command (base install)
├── pipeline/           # the pipelines Debussy ships, one package per pipeline type
│   ├── data_ingestion/ #   BigQuery and RDBMS sources to the warehouse: composition/,
│   │                   #   config/, movement.py, phrase/, motif/, protocols.py
│   ├── data_transformation/  # dbt: composition.py, config.py, movement.py, phrase.py...
│   └── reverse_etl/    #   from the warehouse back to databases and files
└── provider/           # where the data and the credentials are, grouped by kind
    ├── __init__.py     #   PROVIDER_PACKAGES, and what each package may declare
    ├── routing/        #   neutral routers that read the declarations: warehouse, spark,
    │                   #   storage, resources (debussy env check / create)
    ├── connections/    #   a connection's settings, secrets (secrets.py), credentials
    │                   #   staged for remote jobs (staged.py), database drivers
    │                   #   (drivers.py), downloaded JARs (jars.py)
    ├── cloud/          #   where pipelines run and keep their files:
    │   ├── gcp/        #     Cloud Storage, BigQuery (bigquery/), Dataproc (dataproc/),
    │   │               #     Secret Manager (extra: gcp); airflow.py (extra: airflow-gcp)
    │   ├── aws/        #     S3 with boto3, the local Spark runner's S3A (extra: aws)
    │   ├── azure/      #     ADLS Gen2, the local Spark runner's ABFS (extra: azure)
    │   └── nocloud/    #     local folders, a DuckDB warehouse (duckdb/), the local
    │                   #     Spark runner (extra: nocloud)
    ├── platform/       #   data platforms on any cloud:
    │   └── actian/     #     Ingres sources and the Actian warehouse (data_platform/),
    │                   #     over ODBC or JDBC (extras: actian, actian-jdbc)
    └── transfer/       #   ways to move files that are no cloud's storage:
        └── sftp/       #     SFTP with paramiko; airflow.py uses the SFTP provider
```

#### Where to add things

- A pipeline type or a motif goes in `pipeline/`, one package per pipeline type (see [Code layout rules](Contributing-Guide#code-layout-rules)). Motifs describe their work as `TaskSpec` objects (`debussy.core.contracts.tasks`): a Python callable, or a named action such as `warehouse.load`. Each family of actions has a contract module in `debussy.core.contracts.actions` (`warehouse`, `spark`, `storage`, `rdbms`, `credentials`, `dbt`) with the action names and their params; a new pipeline type is registered in `COMPOSITION_TYPES` (`debussy/pipeline/__init__.py`). Motifs that emit neutral actions have neutral names (`LoadStorageToTableMotif`, `CreateTableMotif`, `WarehouseQueryMotif`...).
- A new family of actions gets its contract module in `core/contracts/actions/`. A named action is implemented once per orchestrator: locally as a callable, usually from a provider (`LOCAL_ACTIONS` in the provider package, collected by `orchestrator/local/actions.py`), and on Airflow as an operator. A cloud action's operator is declared in the Airflow side of its provider (`airflow.py`: `OPERATOR_ACTIONS` and `FACTORIES`), which `orchestrator/airflow/tasks/actions.py` collects; cloud-neutral actions are declared there directly, with their operators in `orchestrator/airflow/operators/`.
- A provider goes in `provider/<kind>/<name>/` (`cloud/`, `platform/`, `transfer/`; a new kind, such as `api/` for web API sources, adds its package) with its extra, and in `PROVIDER_PACKAGES`. Its `__init__` declares what it offers, and the routers, the core and the orchestrators read those declarations, so they name no provider: `FILE_SYSTEMS` and `BUCKETS` (its storage, for runs and for `debussy env`), `STORAGE_SCHEMES` and `BUCKET_URIS` (its URIs), `SCAFFOLD` (its `debussy init` questions), `WAREHOUSES`, `WAREHOUSE_LOAD_SCHEMES` and `WAREHOUSE_CONNECTIONS` (a warehouse and what it reads), `SPARK_RUNNERS` and `SPARK_STORAGE` (Spark), `SECRET_STORES`, `STORAGE_DESTINATIONS`, `LOCAL_ACTIONS`, `EXTRAS` and `AIRFLOW`. The docstring of `debussy.provider` lists them all. `airflow.py` is the only module of a provider that imports Airflow.
- An engine goes in `engine/<engine>/`. An engine that runs outside the task, on a runner, is listed in `ENGINE_PACKAGES` (`debussy/engine/__init__.py`) and declares its `engines.<name>` section (`ENVIRONMENT`) and its `debussy init` questions (`SCAFFOLD`); the providers declare its runners (Spark: `SPARK_RUNNERS`, with the platform each runs on). The core names no engine.
- A warehouse implements the five `warehouse.*` actions of `debussy.core.contracts.actions.warehouse` in `<provider>/<product>/warehouse.py` (BigQuery in `cloud/gcp/bigquery/warehouse.py`, Actian in `platform/actian/data_platform/warehouse.py`), declared in the provider's `WAREHOUSES` (and, for Airflow operators, `AIRFLOW_WAREHOUSES` in its `airflow.py`). It may also define `schema_exists` and `create_schema` for `debussy env`. A cloud's warehouse goes in that cloud's provider (Redshift in `cloud/aws/redshift/`), a cloud-agnostic one in a platform of its own (`platform/snowflake/`). `debussy.provider.routing.warehouse` explains the steps. Without Airflow operators, its actions run in the task with `DebussyActionOperator`.
- On Airflow, a cloud action whose provider is not installed (or with `DEBUSSY__AIRFLOW__USE_PROVIDER_OPERATORS=false`) runs its local function inside the task (`DebussyActionOperator`), with the Airflow connection's credentials and a warning; it needs the cloud's client libraries and loses deferrable mode, job links, job cancellation and OpenLineage.

## Where to go next

- [User's Guide](User's-Guide): install Debussy, define an environment and a pipeline, run it on Airflow or locally.
- [Environment and data layers](Environment-and-data-layers): the environment file, the platform, every key, and the TRACER layers.
- [Testing](https://github.com/debussy-labs/debussy/blob/main/docs/testing.md): what CI runs, and how to test a branch by hand.
- [Contributing Guide](Contributing-Guide): set up a development environment, run the tests and open a pull request.
- [Examples](https://github.com/debussy-labs/debussy/tree/main/examples): every pipeline type, ready to adapt.
- [Changelog](https://github.com/debussy-labs/debussy/blob/main/CHANGELOG.md) and [migration guide](https://github.com/debussy-labs/debussy/blob/main/docs/migration.md), for upgrades from 1.x.
- [Code of Conduct](Code-of-Conduct).
