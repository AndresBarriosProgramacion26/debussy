# ADR-0003: One package named `debussy`, without 1.x shims

- **Status**: Accepted
- **Date**: 2026-11-27

**Context.** 1.x shipped as two packages (`debussy_concert`, `debussy_airflow`) under the old repository name. Keeping both names, or import shims between them, would carry the old split into the new design.

**Decision.** Ship 2.0 as a single package, `debussy`, from the renamed `debussy-labs/debussy` repository. No compatibility imports for 1.x module paths; the old PyPI projects are archived. Python floor raised later to 3.11.5 for a security fix in a dependency ([#99](https://github.com/debussy-labs/debussy/pull/99)).

**Consequences.** One install name and one import root. 1.x users must change imports, which `debussy migrate` and the migration guide cover.

**References.** [#99](https://github.com/debussy-labs/debussy/pull/99); `docs/migration.md`.
