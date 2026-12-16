# ADR-0001: Record architecture decisions

- **Status**: Accepted
- **Date**: 2026-12-16

**Context.** Debussy 2.0 was built in many short PRs over a few weeks. The reasons behind the shape of the code (why core names no cloud, why the environment file has a `platform` section, why reverse ETL truncates a partition) live in PR descriptions, plan documents and conversations. New contributors see the result but not the reasons, and could undo a decision without knowing it was one.

**Decision.** Keep Architecture Decision Records in `docs/adr/`, one Markdown file per decision, numbered, using the template in the [index](README.md#template). A PR that takes a decision of this kind adds or supersedes a record. The Contributing Guide links to the index.

**Consequences.** The history of the 2.0 design becomes reviewable in one place. Records cost a few minutes per decision; small choices stay out to keep the list useful.

**References.** [#134](https://github.com/debussy-labs/debussy/pull/134).
