# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Changed

- Review method now starts with a business domain model before any vulnerability search.
- Mapping covers asynchronous flows: queues, events, scheduled jobs, webhooks, retries and dead-letter queues.
- Each candidate finding goes through a written validation: expected rule, implementation, compensating controls, reachability, business impact, demonstrated or hypothetical.
- Business impact is rated next to the CVSS score.
- Cache invalidation also tracks the dependencies of each file, not only its own hash.
- HTML report escapes all repository content and loads no external resource.
- Scope is the list of paths declared at the start. Without a declared scope, the agent asks for it.
- CVSS score is marked "not computed" when no local calculation is possible, instead of being computed by hand.
- Optional multi-agent delegation is described, with consolidation by the main agent.
- Assisted mode continues on established facts, groups questions by business domain, and suspends only the checks that depend on an unknown rule.
- The work cache lives next to the analysed repository, under a stable repository id. If that location is not allowed, the agent asks, and never writes into the sources.

## [0.1.0] - 2026-12-31

### Added

- Read-only defensive review skill with assisted (default) and autonomous modes.
- HTML report with a CVSS 3.1 score and full vector, certainty level, code path, impact and fix for each finding.
- Private markdown cache keyed by source file hash.
- Instruction files for Claude Code, AGENTS.md readers, GitHub Copilot and Cursor.
- `scripts/sync.sh` to regenerate derived files from `AGENTS.md`.
