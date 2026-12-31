# Changelog

All notable changes to this project are documented here.

## [0.2.3] - 2026-12-31

After reading the first report produced on a real repository.

### Fixed

- The rule matrix holds only implemented transitions, so coverage is no longer inflated by rows of "n/a".
- "Inferred" allows several stated assumptions. Deployment and framework defaults are standing assumptions, stated once in the header.
- Every kept item has a class: stray remarks become anomalies.
- Anomalies and hypotheses carry an identifier, their rule and a recommended fix or proposed answer.
- Reports use paths relative to the repository root, without absolute local paths or user names.
- Reports open with the main result. Contradictions between documents are listed as questions.

## [0.2.2] - 2026-12-31

After a first run on a real repository (Claude Code, Windows).

### Fixed

- Skeleton or specification-only repositories: the agent now says so after reconnaissance and limits the review.
- Install commands for Windows PowerShell.

## [0.2.1] - 2026-12-31

### Fixed

- Generated frontmatter was invalid YAML (unquoted colon in the description). The description is now a quoted string.
- Technical flaws had no rule to cite and could be dropped. A security baseline (`SEC-1` to `SEC-8`) is now part of the method.
- A scope with several repositories had no defined output folder, id or header. A review id covers them.
- Script commands and the home folder are described for systems without `python3` or `~`.
- The report template headings follow the report language.

## [0.2.0] - 2026-12-31

Rework after an independent review of 0.1.0.

### Changed (breaking)

- The source of truth moved to `instructions/sherlock-hunter.md`. Generated files are `skill/SKILL.md` and the `dist/` folder. The root `AGENTS.md`, `CLAUDE.md`, `.github/` and `.cursor/` files were removed.
- The skill is installed outside the analysed repository (`~/.sherlock-hunter`). Scripts are resolved from the skill folder, never from the scope.
- Output moved to `sherlock-hunter-output/<repo-id>/`, next to the repository: the report at the top, the cache in `cache/`. The `.revue-cache` folder is no longer used.

### Added

- Activation clause: the instructions apply only during a requested review.
- `skill/scripts/fingerprint.py`: read-only file hashes, repository id and commit. It never prints the remote URL.
- `skill/templates/report.html`: report skeleton with nine fixed sections.
- Business rules have a source and a status (confirmed, observed, unknown).
- Domain model, operation traces and rule matrix are required artifacts, with fixed tables and stable identifiers.
- Rule matrix with 14 themes, including tenant isolation, server-owned fields, numeric rules, partial failure, time and uniqueness.
- Question protocol for assisted mode: one stop after the domain model.
- Strategy for large repositories: priorities, progress file, clean stop, coverage figures.
- Rules for choosing CVSS metrics, with one justification per metric.
- Stable finding identifiers, fixed sort order, ISO dates.

### Fixed

- The method no longer requires programs that the rules forbid.
- Method order: operations are traced before the rules are checked against them.
- Classes and certainty levels no longer overlap. Repeated, concurrent and out-of-order executions count as reachable.
- A missing check covered by another component becomes an anomaly instead of being dropped without trace.
- Untrusted content: comments and documents never prove a control; the cache read back is data; instructions found in the scope are listed.
- Secrets are never written, even partially, in replies, cache or report.
- Scope: what the method needs outside the scope is listed, not read.
- Dependency wording: manifests and lock files are read; no registry is queried.
- Documentation no longer presents the calculator's expected values as confirmed by FIRST.

## [0.1.0] - 2026-12-31

### Added

- Read-only defensive review skill with assisted (default) and autonomous modes.
- HTML report with a CVSS 3.1 score, certainty level, code path, impact and fix for each finding.
- CVSS 3.1 calculator and its tests.
- Instruction files for Claude Code, AGENTS.md readers, GitHub Copilot and Cursor.
