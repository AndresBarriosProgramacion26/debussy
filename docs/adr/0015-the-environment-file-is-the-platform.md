# ADR-0015: The environment file is the platform

- **Status**: Accepted (supersedes the `providers.main` layout of [#77](https://github.com/debussy-labs/debussy/pull/77)/#93)
- **Date**: 2026-12-12

**Context.** The first environment layout named a map of `providers` and pointed the warehouse and engines at one of them. With AWS and Azure support, it became unclear which cloud held the platform's buckets.

**Decision.** One environment file describes one data platform. Top level: `platform` (the single cloud of all buckets: type, connection, project, region), optional `providers` (only *other* clouds, for sources and reverse ETL destinations), `warehouse`, `layers`, `engines`. Bucket values carry no scheme (the platform decides it). A warehouse that is a service of its own (Actian) has its own `warehouse.connection_id`. `debussy init`, `env check` and `env create` scaffold and verify it; no Terraform. The values are also exported as `DEBUSSY__*` variables: see [ADR-0032](0032-environment-values-are-exported-as-debussy-variables.md).

**Consequences.** Simple files for the common case. Multi-cloud platforms need one file per platform.

**References.** [#77](https://github.com/debussy-labs/debussy/pull/77), [#93](https://github.com/debussy-labs/debussy/pull/93), [#94](https://github.com/debussy-labs/debussy/pull/94); wiki "Environment and data layers".
