# ADR-0005: Pre-releases per phase, published from tags

- **Status**: Accepted
- **Date**: 2026-11-28

**Context.** Publishing after every PR floods PyPI and asks testers to follow a moving target. Publishing only at 2.0.0 gives no outside feedback.

**Decision.** Publish a pre-release at the end of each phase or of a block of PRs worth testing from outside: `2.0.0.devN` (Phases 1-2), `2.0.0rcN` (Phases 3-4), then `2.0.0` final after the maintainer has tested every flow against every supported database. Releases are cut by a PR that bumps `__version__` and the CHANGELOG, then a `v<version>` tag; `release.yml` checks the tag against the built version, publishes with PyPI Trusted Publishing and creates the GitHub release.

**Consequences.** No PyPI tokens in the repository. Testers install `pip install debussy` and get the latest pre-release while no final exists.

**References.** [#55](https://github.com/debussy-labs/debussy/pull/55), [#117](https://github.com/debussy-labs/debussy/pull/117); `.github/workflows/release.yml`; `docs/testing.md` release checklist.
