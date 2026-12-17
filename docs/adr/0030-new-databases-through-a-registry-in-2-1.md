# ADR-0030: New databases through a registry, in 2.1

- **Status**: Superseded by [ADR-0037](0037-a-database-registry-in-2-0.md)
- **Date**: 2026-12-10

**Context.** Oracle, Db2, Actian Informix and Zen, and later NoSQL stores were requested. Today each database is wired in several places.

**Decision.** In 2.1, first add a database registry (dialect, drivers in fallback order per [ADR-0023](0023-database-drivers-with-an-ordered-fallback.md), Spark JDBC URL, default port), then one PR per database. Tests of unsupported databases use a made-up name (`nosuchdb`).

**Consequences.** Adding a database becomes one registry entry plus tests. 2.0 keeps the current set (MySQL, PostgreSQL, SQL Server, SQLite, Ingres).
