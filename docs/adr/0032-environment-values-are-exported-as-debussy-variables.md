# ADR-0032: Environment values are exported as `DEBUSSY__*` variables

- **Status**: Proposed (records current behavior; the review asks to confirm where it happens)
- **Date**: 2026-12-16 (behavior since [#77](https://github.com/debussy-labs/debussy/pull/77))

**Context.** Pipelines refer to environment values in YAML (`${DEBUSSY__ARTIFACT_BUCKET}`, `${DEBUSSY__PROJECT}`), and dbt profiles read them from the process environment. Today `ConfigEnvironment.__post_init__` writes every value of `variables()` to `os.environ` as `DEBUSSY__<KEY>`.

**Decision.** `DEBUSSY__*` variables are public interface: their names are documented and only change with a deprecation ([ADR-0020](0020-neutral-yaml-keys-old-keys-deprecated-until-3-0.md)). One environment is active per process. The export moves out of the constructor into an explicit step (the pipeline loader and the CLI), so that building a `ConfigEnvironment` has no side effect.

**Consequences.** Tests and tools can load several environment files without one overwriting the other. Pipelines and dbt profiles keep working unchanged.

**References.** [#77](https://github.com/debussy-labs/debussy/pull/77); architecture review 2026-12-16, finding 1.
