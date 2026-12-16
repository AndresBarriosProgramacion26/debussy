# ADR-0006: A semantic model: composition, movement, phrase, motif

- **Status**: Accepted (inherited from 1.x, kept in 2.0)
- **Date**: 1.x; restated in Phase 4 ([#81](https://github.com/debussy-labs/debussy/pull/81))

**Context.** Pipelines in data platforms repeat the same shapes (extract a table, land files, load the raw layer, transform, export). Writing each as a hand-made DAG duplicates code and practices drift.

**Decision.** Describe every pipeline with four musical concepts: a **composition** (the pipeline) is made of **movements** (one per table or flow), each made of **phrases** (stages), each made of **motifs** (single steps). Lifecycle pieces (start/end motifs and phrases) live in `debussy/core/lifecycle.py`; `debussy/core/model/` holds only the four concepts, one file each.

**Consequences.** Templates (pipeline types) are compositions of reusable motifs. The vocabulary is unusual and must be explained in the docs (User's Guide).
