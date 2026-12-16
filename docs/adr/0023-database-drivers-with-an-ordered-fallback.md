# ADR-0023: Database drivers with an ordered fallback

- **Status**: Accepted
- **Date**: 2026-12-11

**Context.** Some databases (Actian Ingres) have several drivers (ODBC, JDBC) and none works everywhere (ODBC client is x86_64 only on macOS).

**Decision.** Each database lists its drivers in order; the first that loads wins and each skipped driver is logged. A driver named in the connection disables the fallback. Login and network errors never fall back, so a wrong password is not hidden.

**Consequences.** Pipelines run on more machines without configuration. The registry of drivers per database becomes part of [ADR-0030](0030-new-databases-through-a-registry-in-2-1.md).

**References.** [#91](https://github.com/debussy-labs/debussy/pull/91).
