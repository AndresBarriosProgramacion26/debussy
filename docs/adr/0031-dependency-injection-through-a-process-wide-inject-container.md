# ADR-0031: Dependency injection through a process-wide `inject` container

- **Status**: Proposed (records current behavior; the review asks to confirm or replace it)
- **Date**: 2026-12-16 (mechanism inherited from 1.x)

**Context.** Compositions, movements, phrases and motifs need the pipeline config and the orchestrator's workflow service. 1.x resolved them with the `inject` library, and 2.0 kept it: `build_workflow` (`core/contracts/workflow.py`) calls `inject.clear_and_configure` for each pipeline and binds `PWorkflowService` and `ConfigComposition`; the model base classes receive them through `@inject.params`.

**Decision.** Keep the container for 2.0, with one rule: a process builds one pipeline at a time. `build_workflow` is the only place that configures it. The constructors already accept `config` and `workflow_service` as keyword arguments; new code passes them explicitly, and the container stays at the edge.

**Consequences.** Building two pipelines in parallel in one process is unsupported (not tested; inferred from the global container). The dependencies are invisible in signatures. Open question for 2.1: drop `inject` and pass both objects explicitly, which is the review's recommendation.

**References.** Architecture review 2026-12-16, finding 2.
