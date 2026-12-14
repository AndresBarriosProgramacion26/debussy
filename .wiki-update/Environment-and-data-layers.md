# Environment and data layers

The environment file describes one data platform: the cloud it runs on, its warehouse, where each layer of data lives, and the engines' settings. Pipelines never hard-code a bucket or a dataset: they read them from the environment, so the same pipeline runs on BigQuery on Google Cloud, on Actian on AWS or Azure, and on DuckDB on a laptop by switching the file.

1. [Where the file comes from](#where-the-file-comes-from)
2. [The TRACER layer model](#the-tracer-layer-model)
3. [The file](#the-file)
4. [Every key](#every-key)
5. [Example: Google Cloud](#example-google-cloud)
6. [Example: AWS or Azure](#example-aws-or-azure)
7. [Example: local, no cloud](#example-local-no-cloud)
8. [Checking and creating the buckets and schemas](#checking-and-creating-the-buckets-and-schemas)
9. [Upgrading an older file](#upgrading-an-older-file)

## Where the file comes from

`debussy init` writes it for you. It asks for the platform (`gcp`, `aws`, `azure`, or `none` for local folders and DuckDB), the cloud's project or account, the warehouse (only the ones that read the platform's storage) and where each layer lives, with a default for each question: press Enter to accept it.

```bash
debussy init
debussy init envs/prod.yaml --set project=my-project --no-input
debussy init --set platform=aws --set bucket=my-company-debussy --no-input
debussy init --set platform=none --no-input
```

`--set KEY=VALUE` answers a question ahead (repeatable), `--no-input` asks nothing and takes the defaults, and `--force` overwrites an existing file. The file is validated before it is written.

Who reads it:

- **The `debussy` command**: `--env FILE`; without it, `$DEBUSSY_ENVIRONMENT_FILE`; without that, the nearest `environment.yaml` (or `.yml`) next to the pipeline or in a parent folder (`debussy env` starts from the current folder).
- **Airflow**: `load_dags(globals(), pipelines_dir="pipelines", environment_file="pipelines/environment.yaml")`.

Loading the environment exports every key as a variable `DEBUSSY__<KEY>` (`DEBUSSY__PROJECT`, `DEBUSSY__RAW_DATASET`, `DEBUSSY__RAW_VAULT_BUCKET`...), which compositions read as `${DEBUSSY__<KEY>}` and dbt profiles as `{{ env_var('DEBUSSY__RAW_DATASET') }}`. The bucket variables hold URIs (`gs://my-bucket/raw_vault`), so pipelines write `${DEBUSSY__ARTIFACT_BUCKET}/path`. The [examples](https://github.com/debussy-labs/debussy/tree/main/examples) run on your platform after `debussy init`, with no other change.

## The TRACER layer model

Debussy is opinionated about the layers a data platform has. It follows the **TRACER** model: four inbound layers (**T**ransient, **R**aw, **C**lean, **E**nhanced) and one outbound layer (**R**everse ETL). The environment names every layer, also the ones no shipped pipeline writes yet, so that new template pipelines and your own pipelines share the same places.

```mermaid
flowchart LR
  SRC[(Source)]
  subgraph T[Transient]
    L[landing_bucket<br/>data as it arrives]
  end
  subgraph R[Raw]
    RV[raw_vault_bucket<br/>Parquet, full history]
    RT[raw_dataset<br/>raw tables]
  end
  subgraph C[Clean]
    TR[trusted_dataset]
  end
  subgraph E[Enhanced]
    RF[refined_dataset]
  end
  subgraph RE[Reverse ETL]
    Q[reverse_etl_dataset<br/>query result]
    TMP[temp_dataset<br/>snapshot]
    F[reverse_etl_bucket<br/>files]
  end
  DST[(Database, SFTP,<br/>storage)]
  SRC --> RV --> RT --> TR --> RF --> Q --> TMP --> F --> DST
  SRC -.-> L -.-> RV
```

- **Transient**: data as it arrives, before any change. Reserved for template pipelines that land files first; the shipped ingestion reads the source directly.
- **Raw**: the data in a uniform format with its load metadata (`_load_flag`, `_ts_window_start`, `_ts_window_end`, `_ts_logical`, `_ts_ingestion`, `_hash_key`). Debussy writes it twice: the **raw vault** in storage, Parquet partitioned by the load window and kept so any table can be rebuilt, and the **raw tables** in the warehouse, where each run replaces its window's partition.
- **Clean**: quality checks, deduplication and validation. Built today by your dbt project (`WarehouseTransformationPhrase`), which takes its datasets from `profiles.yml`: point them at `trusted_dataset`. A raw-to-clean curation template is planned.
- **Enhanced**: business rules and enrichment, built the same way, in `refined_dataset`.
- **Reverse ETL**: a query writes a result table in `reverse_etl_dataset` (replacing the run date's partition, so a rerun does not duplicate rows), a snapshot of it goes to `temp_dataset`, and the snapshot is extracted to files in `reverse_etl_bucket`, then delivered to a database, an SFTP server or storage.

Outside Debussy: data catalog, lineage, observability and Data Vault modeling belong to the platform around it, not to the framework.

## The file

```yaml
platform:                        # the cloud the data platform runs on
  type: gcp                      # gcp, aws or azure
  connection_id: google_cloud_debussy
  project: my-gcp-project
  region: us-central1
  zone: us-central1-a

providers:                       # optional: other clouds the pipelines read from or write to
  partner_aws:
    type: aws
    connection_id: aws_partner
    region: us-east-1

warehouse:
  type: bigquery                 # bigquery, actian or duckdb

layers:
  transient:
    landing_bucket: my-company-debussy/landing
  raw:
    raw_vault_bucket: my-company-debussy/raw_vault
    raw_dataset: debussy_raw
  clean:
    trusted_dataset: debussy_trusted
  enhanced:
    refined_dataset: debussy_refined
  reverse_etl:
    reverse_etl_dataset: debussy_reverse_etl
    temp_dataset: debussy_temp
    reverse_etl_bucket: my-company-debussy/reverse_etl

engines:                         # optional: only for pipelines that use the engine
  spark:
    runner: dataproc_serverless
    staging_bucket: my-company-debussy/staging
    artifact_bucket: my-company-debussy/artifacts
```

Five sections:

- **`platform`**: the cloud the data platform runs on. Every bucket of the file lives on it, the cloud warehouse (BigQuery) and the Spark runners use its credentials and its project and region. `type` is the provider package (`gcp` is `debussy.provider.cloud.gcp`). Without a platform (or with `platform: none` in `debussy init`), buckets are local folders.
- **`providers`** (optional): the other clouds of a multi-cloud company, by a name you choose, for the pipelines' sources and reverse ETL destinations (an `s3://` destination uses the `aws` entry's credentials). They never hold the platform's buckets.
- **`warehouse`**: where the `warehouse.*` actions (tables, loads, queries, extracts) run. A cloud warehouse uses the platform's connection; a warehouse that is a service of its own, such as Actian, has its own `connection_id`. Each warehouse reads some storages only (BigQuery reads Cloud Storage; Actian reads Cloud Storage, S3 and ADLS; DuckDB reads local folders), and a file whose platform it cannot read fails to load. Without a warehouse, a local run uses DuckDB in the local home (`.debussy/local/data/warehouse.duckdb`, and `.debussy/local/data/storage` as the storage root) with a warning, and an Airflow DAG fails to build, since a DuckDB file on a worker's disk would lose the data.
- **`layers`**: the TRACER layers, with an explicit name for each place. Users can point each one anywhere, so every key keeps its own name, unique across the file.
- **`engines`**: settings an engine needs. Only `spark` has some; pandas needs none.

**Buckets have no scheme**: write `my-company-debussy/raw_vault` (a bucket, then a folder in it), and the platform's cloud gives the scheme: `gs://` on Google Cloud, `s3://` on AWS, and on Azure `abfss://<container>@<account>.dfs.core.windows.net/<path>`, from the platform's `account`. A value with a scheme fails with the same value without it. Without a platform, a bucket value is a local path (`/data`, `./data`, `~/data`).

**Table names** are `<catalog>.<schema>.<table>`: the schema is a layer's dataset, and the catalog is the warehouse's `catalog`, else the platform's project. DuckDB ignores the catalog.

## Every key

| Key | Required | Used by | Values |
| --- | --- | --- | --- |
| `platform.type` | on a cloud | everything that touches storage | `gcp`, `aws`, `azure` |
| `platform.connection_id` | on a cloud | storage, the cloud warehouse, Spark runners, dbt | an Airflow connection; locally `DEBUSSY__GCP__<ID>`, `DEBUSSY__AWS__<ID>` or `DEBUSSY__AZURE__<ID>`, else the environment's identity (Application Default Credentials, the AWS profile or role, `DefaultAzureCredential`) |
| `platform.project` | with GCP | table names, bucket and dataset creation, Dataproc | the GCP project |
| `platform.region`, `zone` | no | bucket creation, Spark runners | the cloud's region and zone |
| `platform.account` | with Azure | the ADLS URIs | the storage account (with hierarchical namespace) |
| `providers.<name>.type`, `connection_id`, `region`... | no | sources and destinations on that cloud | as for the platform |
| `warehouse.type` | on Airflow | every `warehouse.*` action | `bigquery`, `actian`, `duckdb` |
| `warehouse.connection_id` | with Actian | the warehouse's own connection | an Airflow connection, locally `DEBUSSY__CONNECTION__<ID>` |
| `warehouse.catalog` | no | table names | default: the platform's project; Actian: the database |
| `layers.transient.landing_bucket` | no | Transient layer, reserved for templates | bucket or folder |
| `layers.raw.raw_vault_bucket` | yes | ingestion: the raw vault | bucket or folder |
| `layers.raw.raw_dataset` | yes | ingestion: the raw tables | dataset or schema |
| `layers.clean.trusted_dataset` | yes | Clean layer (dbt today, templates later) | dataset or schema |
| `layers.enhanced.refined_dataset` | no | Enhanced layer (dbt today, templates later) | dataset or schema |
| `layers.reverse_etl.reverse_etl_dataset` | yes | reverse ETL: the query result | dataset or schema |
| `layers.reverse_etl.temp_dataset` | yes | reverse ETL: the snapshot | dataset or schema |
| `layers.reverse_etl.reverse_etl_bucket` | yes | reverse ETL: the files | bucket or folder |
| `engines.spark.runner` | only with Spark | where Spark jobs run | `dataproc`, `dataproc_serverless` (GCP), `local` (any platform) |
| `engines.spark.staging_bucket` | only with Spark | the job's staged credentials and temporary files | bucket or folder |
| `engines.spark.artifact_bucket` | with a cluster runner | the job files, uploaded by `debussy env create` | bucket |
| `engines.spark.options` | no | the runner's own settings (cluster, batch...) | a mapping |

A runner of another cloud fails ("The dataproc runner runs on a gcp platform"). A pipeline that uses Spark when the environment has no `engines.spark` fails with a message naming the missing section. An unknown key fails too, naming it.

## Example: Google Cloud

```bash
debussy init --set project=my-project --no-input
export DEBUSSY__GCP__GOOGLE_CLOUD_DEBUSSY='{"project": "my-project", "key_path": "~/keys/debussy.json"}'
debussy env check
debussy env create
```

This writes the layout above, with every bucket under `my-project-debussy/<layer>` and the datasets `debussy_raw`, `debussy_trusted`, `debussy_refined`, `debussy_reverse_etl` and `debussy_temp`, so Debussy's datasets sort together in a shared project. On Airflow, `connection_id` names an Airflow connection, for example `AIRFLOW_CONN_GOOGLE_CLOUD_DEBUSSY` with a `key_path` in its extra (and `"use_legacy_sql": false`, which the Google provider reads from the connection).

## Example: AWS or Azure

On AWS or Azure the warehouse is Actian (the Actian Data Platform Warehouse or the Actian Analytics Engine), with its own connection, and Spark runs with the `local` runner for now (EMR comes after 2.0.0rc2).

```yaml
platform:
  type: azure                    # or aws, with region and no account
  connection_id: azure_debussy
  account: mycompanydebussy
  region: eastus
warehouse:
  type: actian
  connection_id: actian_warehouse
  catalog: my-database
layers:
  raw:
    raw_vault_bucket: debussy/raw_vault    # the container, then a folder
    raw_dataset: debussy_raw
  # ...
```

Install `debussy[aws]` or `debussy[azure]` (`airflow-aws`, `airflow-azure` on Airflow). Credentials come from `DEBUSSY__AWS__<ID>` (`aws_access_key_id`, `aws_secret_access_key`, `region_name`...) or `DEBUSSY__AZURE__<ID>` (`account_key`, `sas_token`, or a service principal), else the environment's identity. `debussy env create` creates S3 buckets and ADLS containers. The [local runs guide](https://github.com/debussy-labs/debussy/blob/main/docs/local.md#aws-and-azure) has the details.

## Example: local, no cloud

No file is needed: a local run without a warehouse uses DuckDB and `.debussy/local/data/storage`, with one warning. To pick the places, `debussy init --set platform=none --no-input` writes:

```yaml
warehouse:
  type: duckdb
layers:
  transient:
    landing_bucket: .debussy/local/data/storage/landing
  raw:
    raw_vault_bucket: .debussy/local/data/storage/raw_vault
    raw_dataset: debussy_raw
  clean:
    trusted_dataset: debussy_trusted
  enhanced:
    refined_dataset: debussy_refined
  reverse_etl:
    reverse_etl_dataset: debussy_reverse_etl
    temp_dataset: debussy_temp
    reverse_etl_bucket: .debussy/local/data/storage/reverse_etl
```

`--set base=DIR` puts the folders under another base. On the command line, `debussy run --local` (or `--warehouse FILE` and `--storage-root DIR`) wins over the environment: it picks DuckDB and maps `<scheme>://<bucket>/<path>` to `DIR/<bucket>/<path>`, so a cloud environment also runs with no cloud. Every `*_dataset` is a DuckDB schema. The [local runs guide](https://github.com/debussy-labs/debussy/blob/main/docs/local.md) has the details.

## Checking and creating the buckets and schemas

```bash
debussy env check
debussy env create
debussy env create --yes
```

`env check` lists each bucket once, with the keys that use it, and each warehouse schema of the layers, with its state: `ok`, `missing`, or `unknown` with the reason (no credentials, no permission). `env create` lists what is missing, asks (`--yes` skips the question), and creates it in the platform's project and region. It never changes or deletes what exists. With Spark, it also creates the staged credentials' folder with an expiry rule (on Azure, set that rule in the storage account's lifecycle management: `env check` reports it as missing) and uploads the job files to `artifact_bucket`. A local path is a folder, created with its parents; on DuckDB a schema is created in the warehouse file. Both exit with 1 while something is missing or unknown, so they fit in CI.

No Terraform or Pulumi is involved: each provider says how to check and create its buckets (`BUCKETS`), and each warehouse its schemas (`schema_exists`, `create_schema`).

## Upgrading an older file

Loading a file in an older layout fails with a message that prints the same values in the new layout: paste it over the file (your comments are not in it). `debussy migrate` rewrites a 1.x file for you.

- **Debussy 1.x and 2.0 pre-releases up to rc1** used a flat file (`project`, `region`, `raw_vault_bucket`, `raw_dataset`... at the top level). `data_lakehouse_connection_id` became the platform's `connection_id`; `raw_vault_dataset` was removed (nothing used it); `staging_bucket` and `artifact_bucket` moved to `engines.spark`.
- **The `providers.main` layout of the 2.0 development branch** (the platform as a named provider, `warehouse.provider`, `engines.spark.provider`, buckets with `gs://`) became `platform`, with buckets without a scheme.
