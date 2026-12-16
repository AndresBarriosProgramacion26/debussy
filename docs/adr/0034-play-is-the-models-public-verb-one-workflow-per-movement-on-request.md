# ADR-0034: `play` is the model's public verb; one workflow per movement on request

- **Status**: Accepted
- **Date**: 2026-12-16

**Context.** Every level of the semantic model ([ADR-0006](0006-a-semantic-model-composition-movement-phrase-motif.md)) had two names for the same method: `play` and `build`, and on compositions `multi_play` and `build_multi_dag`. The architecture review of 2.0.0rc2 proposed dropping one name, and removing `multi_play`, which no shipped pipeline used. The musical vocabulary reads better with `play`: a composition is played, and `auto_play()` already uses the verb. `multi_play` builds one workflow per movement, which has real uses (each table runs, fails and is rerun on its own) but could not be chosen from YAML.

**Decision.** `play` is the public verb of the model; `build` and `build_multi_dag` are the hooks that do the work and that subclasses override (not renamed, not private). On a composition, `play` builds what the pipeline asks: one workflow (`build`), or one per movement (`multi_play`) when `pipeline.split_by_movement: true`. Each per-movement workflow has the id `<pipeline id>.<movement name>`, gets every setting of `pipeline:`, and logs only its own movement's configuration. Locally, `debussy validate`, `plan` and `run` handle every movement in turn, or one with `--movement`.

**Consequences.** No API is removed and the default (one workflow) does not change. Pipelines with many tables can split them without Python. On movements, phrases and motifs, `play` is still an alias of `build`; making it the only documented verb there is a follow-up. Movements of a split pipeline cannot depend on each other, and there is no per-movement schedule.

**References.** [#133](https://github.com/debussy-labs/debussy/pull/133); wiki User's Guide "One workflow per movement"; architecture review 2026-12-16, findings 8 and 9.
