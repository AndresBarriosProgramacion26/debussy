# ADR-0027: Documentation: versioned docs in the repo, reference in the wiki

- **Status**: Accepted
- **Date**: 2026-12-07 (README stays short), 2026-12-16 (overhaul)

**Context.** The README had grown into a manual, and the PyPI page repeats it.

**Decision.** The README is short and aimed at newcomers (why, how it works, quickstart, what's supported). Docs that must match a version live in the repository (`docs/quickstart.md`, `docs/local.md`, `docs/migration.md`, `docs/testing.md`, `examples/README.md`, and these ADRs). Reference and explanation that change less with versions live in the wiki (User's Guide, Environment and data layers, Why Debussy, Integrations, Contributing Guide). README links are absolute so they work on PyPI; detailed diagrams live in the wiki.

**Consequences.** Two places to update; PRs that change behavior list the wiki pages to update.

**References.** [#75](https://github.com/debussy-labs/debussy/pull/75), [#130](https://github.com/debussy-labs/debussy/pull/130), [#132](https://github.com/debussy-labs/debussy/pull/132).
