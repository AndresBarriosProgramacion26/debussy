# Architecture

How Debussy is organized and how a pipeline is built and run, in six diagrams. Each section links the [Architecture Decision Records](adr/README.md) that explain why. The diagrams describe Debussy at the version of this file: a pull request that changes what they show updates them too.

For a shorter overview, see the [README](../README.md#how-it-works); for where to add a new provider, engine or pipeline type, see the wiki's [Contributing Guide](https://github.com/debussy-labs/debussy/wiki/Contributing-Guide).

Contents:

1. [Packages and dependencies](#1-packages-and-dependencies)
2. [Semantic model and task contract](#2-semantic-model-and-task-contract)
3. [Environment configuration](#3-environment-configuration)
4. [Running a pipeline locally](#4-running-a-pipeline-locally)
5. [Building a pipeline on Airflow](#5-building-a-pipeline-on-airflow)
6. [Provider registry](#6-provider-registry)

## 1. Packages and dependencies

Core knows no provider: it reads what the providers declare through the registry ([ADR-0011](adr/0011-core-names-no-provider-declarations-and-guard-tests.md)).

```mermaid
flowchart LR
  cli["cli<br/>init, env, plan, validate, run, migrate"]
  subgraph core["core"]
    config["config<br/>environment, pipeline, loading"]
    model["model<br/>composition, movement, phrase, motif"]
    contracts["contracts<br/>tasks, actions, workflow, table"]
  end
  pipeline["pipeline<br/>data_ingestion, data_transformation, reverse_etl"]
  engine["engine<br/>pandas, spark"]
  subgraph orchestrator["orchestrator"]
    local["local"]
    airflow["airflow"]
  end
  subgraph provider["provider"]
    registry["registry<br/>PROVIDER_PACKAGES, declared(), local()"]
    neutral["routing, connections<br/>(neutral packages)"]
    packs["cloud: gcp, aws, azure, nocloud<br/>platform: actian<br/>transfer: sftp"]
  end
  cli --> config
  cli --> local
  cli --> registry
  pipeline --> model
  pipeline --> contracts
  pipeline --> neutral
  model --> contracts
  config --> registry
  local --> contracts
  local --> registry
  airflow --> contracts
  airflow --> registry
  engine --> neutral
  neutral --> registry
  registry --> packs
```

Arrows point from the importer to the imported package. Only the registry imports provider packages, and `tests/test_provider_registry.py` enforces it for `core`, `orchestrator`, `pipeline` and the neutral packages. Until the follow-up of [ADR-0011](adr/0011-core-names-no-provider-declarations-and-guard-tests.md), the CLI still imports `nocloud` directly and `engine` names Ingres in strings.

## 2. Semantic model and task contract

A composition builds movements, a movement chains phrases, a phrase chains motifs. Each motif describes its work as immutable `TaskSpec`s, and the orchestrator's workflow service turns them into tasks ([ADR-0006](adr/0006-a-semantic-model-composition-movement-phrase-motif.md), [ADR-0008](adr/0008-motifs-emit-named-actions-orchestrators-implement-them.md)).

```mermaid
classDiagram
  direction LR
  class PComposition {
    <<Protocol>>
    +config
    +workflow_service
    +play(movement_builder) PWorkflowDag or list
    +multi_play(movement_builder) list~PWorkflowDag~
    +build(movement_builder) PWorkflowDag
    +build_multi_dag(movement_builder) list~PWorkflowDag~
  }
  class CompositionBase {
    +auto_play()
  }
  class PMovement {
    <<Protocol>>
    +name
    +phrases
    +play(workflow_dag) PMovementGroup
    +build(workflow_dag) PMovementGroup
  }
  class MovementBase
  class PPhrase {
    <<Protocol>>
    +motifs
    +play(workflow_dag, movement_group) PPhraseGroup
    +build(workflow_dag, movement_group) PPhraseGroup
  }
  class PhraseBase {
    +add_motif(motif)
  }
  class PMotif {
    <<Protocol>>
    +name
    +play(workflow_dag, phrase_group) PMotifGroup
    +build(workflow_dag, phrase_group) PMotifGroup
  }
  class MotifBase
  class PTaskMotif {
    <<Protocol>>
    +name
    +tasks() Sequence~TaskSpec~
  }
  class TaskSpec {
    <<frozen dataclass>>
    +name
    +action
    +params
    +templated
    +requires
    +retries
    +always_run
    +render_params(context) dict
  }
  class PWorkflowService {
    <<Protocol>>
    +workflow_dag(dag_id, pipeline)
    +movement_group(group_id, workflow_dag)
    +phrase_group(group_id, workflow_dag, movement_group)
    +motif_group(group_id, workflow_dag, phrase_group)
    +chain_tasks(tasks)
    +build_tasks(group_id, specs, workflow_dag, phrase_group, grouped)
  }
  class AirflowService
  class LocalWorkflowService
  class ActionRegistry~Implementation~ {
    +register(name, implementation)
    +resolve(name)
    +resolve_spec(spec)
    +names()
  }
  PComposition <|.. CompositionBase
  PMovement <|.. MovementBase
  PPhrase <|.. PhraseBase
  PMotif <|.. MotifBase
  CompositionBase ..> PMovement : builds with movement_builder
  MovementBase o-- PPhrase : phrases
  PhraseBase o-- PMotif : motifs
  PTaskMotif ..> TaskSpec : tasks()
  MotifBase ..> PTaskMotif : calls tasks()
  MotifBase ..> PWorkflowService : build_tasks(specs)
  PWorkflowService <|.. AirflowService
  PWorkflowService <|.. LocalWorkflowService
  ActionRegistry ..> TaskSpec : resolve_spec
  note for PWorkflowService "Bound once per pipeline by build_workflow ([ADR-0031](adr/0031-dependency-injection-through-a-process-wide-inject-container.md))"
```

`PTaskMotif` is a protocol of its own (`core/contracts/tasks/spec.py`), not a subtype of `PMotif`; `MotifBase.build` calls `tasks()` and hands the specs to the workflow service. On a composition, `play` builds what `pipeline.split_by_movement` asks: one workflow (`build`), or one per movement (`multi_play`, an alias of `build_multi_dag`, ids `<pipeline id>.<movement name>`). On movements, phrases and motifs, `play` is still an alias of `build` ([ADR-0034](adr/0034-play-is-the-models-public-verb-one-workflow-per-movement-on-request.md)).

## 3. Environment configuration

One environment file describes one data platform: the five TRACER layers, the platform's cloud, other clouds, the warehouse and the engines ([ADR-0014](adr/0014-an-opinionated-layer-model-tracer.md), [ADR-0015](adr/0015-the-environment-file-is-the-platform.md)).

```mermaid
classDiagram
  direction LR
  class ConfigEnvironment {
    <<dataclass>>
    +layers Layers
    +platform Provider
    +providers dict~str, Provider~
    +warehouse Warehouse
    +engines dict~str, Engine~
    +variables() dict
    +storage_uri(value) str
    +engine(name) EngineSettings
    +load_from_file(file_path)
    +load_from_dict(env_config, source)
  }
  class Layers {
    <<dataclass>>
  }
  class TransientLayer {
    +landing_bucket
  }
  class RawLayer {
    +raw_vault_bucket
    +raw_dataset
  }
  class CleanLayer {
    +trusted_dataset
  }
  class EnhancedLayer {
    +refined_dataset
  }
  class ReverseEtlLayer {
    +reverse_etl_dataset
    +temp_dataset
    +reverse_etl_bucket
  }
  class Provider {
    <<dataclass>>
    +type
    +connection_id
    +project
    +region
    +zone
    +options
  }
  class Warehouse {
    <<dataclass>>
    +type
    +connection_id
    +catalog
  }
  class Engine {
    <<dataclass>>
    +runner
    +staging_bucket
    +artifact_bucket
    +options
  }
  class EngineSettings {
    +runner
    +project
    +region
    +zone
    +connection_id
    +staging_bucket
    +artifact_bucket
    +options
  }
  ConfigEnvironment *-- Layers
  Layers *-- TransientLayer : transient
  Layers *-- RawLayer : raw
  Layers *-- CleanLayer : clean
  Layers *-- EnhancedLayer : enhanced
  Layers *-- ReverseEtlLayer : reverse_etl
  ConfigEnvironment o-- Provider : platform, providers
  ConfigEnvironment o-- Warehouse : warehouse
  ConfigEnvironment o-- Engine : engines
  ConfigEnvironment ..> EngineSettings : engine(name)
  note for ConfigEnvironment "Values are exported as DEBUSSY__* variables ([ADR-0032](adr/0032-environment-values-are-exported-as-debussy-variables.md))"
```

The Clean layer's key is `trusted_dataset` and the Enhanced layer's key is `refined_dataset` (table in [ADR-0014](adr/0014-an-opinionated-layer-model-tracer.md)). `EngineSettings` merges an engine's entry with the platform's project, region and connection.

## 4. Running a pipeline locally

The same model produces a local `Plan` or an Airflow DAG; only the workflow service and the action registry change ([ADR-0008](adr/0008-motifs-emit-named-actions-orchestrators-implement-them.md), [ADR-0010](adr/0010-a-local-orchestrator-and-a-cli-without-a-scheduler.md)).

```mermaid
sequenceDiagram
  autonumber
  participant CLI as debussy run
  participant BW as build_workflow
  participant COMP as Composition
  participant MODEL as Movement, Phrase, Motif
  participant LS as LocalWorkflowService
  participant RP as run_plan
  participant REG as Local ActionRegistry
  CLI->>BW: config, composition class, LocalWorkflowService
  BW->>BW: bind config and workflow service
  BW->>COMP: auto_play()
  COMP->>MODEL: play(movement_builder): build, or one workflow per movement
  MODEL->>LS: movement_group, phrase_group, motif_group, chain_tasks
  MODEL->>LS: build_tasks(specs)
  LS-->>CLI: Plan
  CLI->>RP: run_plan(plan, context, select, previous)
  loop each task, in topological order
    RP->>REG: resolve_spec(spec)
    REG-->>RP: implementation
    RP->>RP: render params, call, retry on failure
  end
  RP-->>CLI: RunResult
```

## 5. Building a pipeline on Airflow

```mermaid
sequenceDiagram
  autonumber
  participant DAG as DAG file
  participant LD as load_dags
  participant BW as build_workflow
  participant COMP as Composition
  participant MODEL as Movement, Phrase, Motif
  participant AS as AirflowService
  participant BT as build_task
  participant REG as Airflow ActionRegistry
  DAG->>LD: globals(), pipelines folder, environment file
  loop each pipeline in the folder
    LD->>BW: config, composition class, AirflowService
    BW->>COMP: auto_play()
    COMP->>MODEL: play(movement_builder): build, or one workflow per movement
    MODEL->>AS: build_tasks(specs)
    AS->>BT: build_task(spec, dag, task_group)
    BT->>BT: check_capabilities(spec)
    BT->>REG: resolve(spec.action)
    REG-->>BT: operator factory (provider operator, or DebussyActionOperator fallback)
    BT-->>AS: Airflow operator
    AS-->>LD: Airflow DAG
  end
  LD-->>DAG: DAGs added to globals()
```

When an action is a Python callable instead of a name, `build_task` wraps it in a `PythonOperator`. [ADR-0009](adr/0009-provider-operators-first-on-airflow-framework-code-as-fallback.md) explains when the fallback operator is used.

## 6. Provider registry

Each provider declares what it offers, and consumers read the merged declarations, so adding a provider does not touch core ([ADR-0011](adr/0011-core-names-no-provider-declarations-and-guard-tests.md)).

```mermaid
flowchart LR
  subgraph providers["PROVIDER_PACKAGES"]
    gcp["cloud.gcp"]
    aws["cloud.aws"]
    azure["cloud.azure"]
    nocloud["cloud.nocloud"]
    actian["platform.actian"]
    sftp["transfer.sftp"]
  end
  decl["Declarations in each package's __init__<br/>WAREHOUSES, WAREHOUSE_CONNECTIONS, BUCKETS, BUCKET_URIS,<br/>FILE_SYSTEMS, STORAGE_SCHEMES, STORAGE_DESTINATIONS,<br/>SPARK_RUNNERS, SPARK_STORAGE, SECRET_STORES,<br/>LOCAL_ACTIONS, SCAFFOLD, ENVIRONMENT, EXTRAS<br/>AIRFLOW: name of the package's Airflow module"]
  reg["debussy.provider.declared(name)<br/>merges the dictionaries"]
  providers --> decl
  decl --> reg
  reg --> routing["provider.routing<br/>warehouse, spark, storage, resources"]
  reg --> conn["provider.connections<br/>secrets, staged credentials, drivers"]
  reg --> envdecl["core.config.environment<br/>scaffold, validation"]
  reg --> loc["orchestrator.local<br/>action registry"]
  reg --> afl["orchestrator.airflow<br/>action registry, airflow_modules()"]
```

The box lists the main declarations read through `declared()` on 2.0.0rc2; the full list, with what each one means, belongs in the wiki's "Where to add things". `AIRFLOW` points at the package's Airflow module, which the Airflow orchestrator imports only when it builds DAGs.
