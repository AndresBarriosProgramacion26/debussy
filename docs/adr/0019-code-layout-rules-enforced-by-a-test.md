# ADR-0019: Code layout rules enforced by a test

- **Status**: Accepted
- **Date**: 2026-12-08/09

**Context.** The package grew in flat directories with long modules and names that repeated their path (`reverse_etl/movement/reverse_etl.py`).

**Decision.** The code follows these rules: top-level packages by domain (`core`, `cli`, `pipeline`, `engine`, `provider`, `orchestrator`); 5 to 15 items per directory; 2 to 4 levels; modules of 200 to 500 lines with a ceiling of 600 (domain beats size); no module or package name repeats a name in its import path; a protocol lives with the consumer that defines it and moves up to `debussy.core.model` when several pipeline types consume it. `tests/test_code_layout.py` enforces the measurable rules.

**Consequences.** Contributors find code by domain. Breaking a rule needs a test exception, which makes it visible in review. The test checks only the upper limits (more than 15 items, more than 4 levels, more than 600 lines); the lower ones are guidance. The no-repeated-name rule pushes some classes into a package's `__init__.py`: `ConfigEnvironment` lives in `core/config/environment/__init__.py` (579 lines, close to the ceiling), so its next growth must split it.

**References.** [#81](https://github.com/debussy-labs/debussy/pull/81), [#82](https://github.com/debussy-labs/debussy/pull/82); wiki Contributing Guide "Code layout rules".
