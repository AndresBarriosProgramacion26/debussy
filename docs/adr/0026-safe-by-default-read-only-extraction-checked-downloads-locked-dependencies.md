# ADR-0026: Safe by default: read-only extraction, checked downloads, locked dependencies

- **Status**: Accepted
- **Date**: 2026-12-10 to 2026-12-14

**Context.** A framework that connects to production databases and downloads JARs is an attack surface.

**Decision.** Extraction sessions are read-only, with warnings for destructive settings. Downloaded JARs are checked against SHA-256 checksums. Dependencies are locked (`uv.lock`, `uv lock --check` and an audit in CI). Ruff security rules (S) run in CI. Some guards are repository settings, not files, enabled on 2026-12-10: CodeQL default setup (runs on every PR), private vulnerability reporting, secret scanning with push protection and Dependabot security updates. `SECURITY.md` promises a 7-day acknowledgement.

**Consequences.** Some CI time and lock maintenance (Dependabot). The settings-based guards cannot be checked from a clone; the Contributing Guide lists them, and a versioned CodeQL workflow would make them reviewable if that matters later.

**References.** [#89](https://github.com/debussy-labs/debussy/pull/89) (community files), [#102](https://github.com/debussy-labs/debussy/pull/102), [#103](https://github.com/debussy-labs/debussy/pull/103), [#107](https://github.com/debussy-labs/debussy/pull/107), [#108](https://github.com/debussy-labs/debussy/pull/108), [#109](https://github.com/debussy-labs/debussy/pull/109).
