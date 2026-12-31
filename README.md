# sherlock-hunter

A read-only defensive code review skill for AI coding agents. It reads the code of a repository (services, gateways, endpoints, business rules) and reports likely security flaws and business-logic defects. Each finding gets a CVSS 3.1 score, a business impact rating and a certainty level, and is written to an HTML report.

Nothing is executed on the analysed code and no request is sent. The skill reads code and configuration only. The one program it runs is its own CVSS calculator.

> Use it only on code you are authorized to review.

## What it does

- Reconstructs the business domain before looking for flaws: entities, actors, permissions, lifecycle, transitions, invariants, side effects.
- Maps synchronous and asynchronous flows: routes, queues, events, scheduled jobs, webhooks, retries, dead-letter queues.
- Reviews authentication, sessions, access control, business logic, input handling, sensitive data, CORS and headers, dependencies (lock files only), and CI/CD workflows.
- Validates each candidate in writing before reporting it: expected rule, implementation, compensating controls, reachability, business impact, and what is demonstrated versus assumed.
- Scores each finding with a deterministic CVSS 3.1 calculator (`skill/scripts/cvss31.py`, standard library only).
- Traces each business operation end to end across services, events and jobs.
- Writes one HTML report per review. Vulnerabilities name the business rule they violate; anomalies and hypotheses are listed apart, without a CVSS score. Every value from the repository is escaped.
- Keeps a private cache next to the analysed repository, keyed by file hashes and their dependencies, so a large project can be reviewed again without re-reading unchanged files.

## What it does not do

- It does not execute the analysed application, run its tests, or call any endpoint, service, gateway or database.
- It does not write payloads, attack scenarios or exploit steps, in any output.
- It does not modify source files.

## Modes

| Mode | Behavior |
|---|---|
| **Assisted** (default) | No inference. Unknowns are grouped by business domain and asked as questions. The analysis continues on established facts, and only the checks that depend on an unknown rule are suspended. |
| **Autonomous** | The agent infers roles, business rules and data flows. Each inference is marked "inferred". |

## Install

Clone the repository, then copy the files for your agent into your project.

| Agent | What to copy | Destination in your project |
|---|---|---|
| Claude Code (skill) | the whole `skill/` folder: `SKILL.md` and `scripts/` | `.claude/skills/sherlock-hunter/` |
| Claude Code (instructions) | `CLAUDE.md` | `CLAUDE.md` (imports `AGENTS.md`) |
| Codex, Cursor, GitHub Copilot, other AGENTS.md readers | `AGENTS.md` and `skill/scripts/cvss31.py` | `AGENTS.md` at the root; the calculator in `scripts/` |
| GitHub Copilot (legacy path) | `.github/copilot-instructions.md` | same path |
| Cursor (rule) | `.cursor/rules/sherlock-hunter.mdc` | same path |
| Gemini CLI, Aider, others | `AGENTS.md` and `skill/scripts/cvss31.py` | configure the agent to read `AGENTS.md`, see its documentation |

Claude Code, project scope:

```bash
git clone https://github.com/hayupisama/221-sherlock.git
mkdir -p /path/to/your-repo/.claude/skills/sherlock-hunter
cp -r 221-sherlock/skill/. /path/to/your-repo/.claude/skills/sherlock-hunter/
```

AGENTS.md readers:

```bash
cp 221-sherlock/AGENTS.md /path/to/your-repo/AGENTS.md
mkdir -p /path/to/your-repo/scripts
cp 221-sherlock/skill/scripts/cvss31.py /path/to/your-repo/scripts/cvss31.py
```

For Claude Code across all projects, copy the `skill/` folder to `~/.claude/skills/sherlock-hunter/`.

Restart the agent after copying, so it loads the new files.

## Use

In the target repository, ask the agent:

> Run sherlock-hunter in assisted mode on this repository.

The agent produces:

- a private `.revue-cache/<repo-id>/` folder, created next to the repository and not inside it;
- one `report-review-<repo>-<date>.html` file. This is the only file meant for you to read.

## Verify the install

Run the check on a repository you own that is not in production, or on a public open-source project cloned locally. Do not point the agent at a live system.

- [ ] The agent states which mode it uses.
- [ ] A `.revue-cache/<repo-id>/` folder appears next to the repository, and nothing is added inside it.
- [ ] One `report-review-<repo>-<date>.html` file is produced.
- [ ] Each vulnerability names the business rule it violates, and lists its components in order.
- [ ] Each vulnerability has a CVSS 3.1 score with its full vector, or "not computed" if the calculator could not run.
- [ ] Each vulnerability has a business impact rating, a certainty level, a path, an impact and a fix.
- [ ] Anomalies and hypotheses appear in their own sections, without a CVSS score.
- [ ] No finding contains an attack scenario, a payload or a test command.
- [ ] No secret value appears in the output.
- [ ] No network request was made, and no application or test code was run. The only program run is the CVSS calculator.

If an item fails, do not use the skill on that repository. Open an issue with the agent name and the failing item.

## Reading the report

- **Domain model summary**: the entities, actors, states and invariants the agent reconstructed. Check it first: every finding depends on it.
- **CVSS score**: computed by the calculator from the vector, not tested against the running system. Metrics the code cannot prove are listed as assumptions. The calculator checks the vector, not whether the chosen metrics fit the code.
- **Business impact**: rated per dimension (process integrity, data, financial, legal, continuity, affected entities). Use it alongside CVSS, because CVSS does not measure business severity.
- **Certainty level**:
  - `verified in code`: the full code path was read.
  - `inferred`: the finding depends on an assumption.
  - `to be confirmed`: an open question remains.
- **Not covered**: what the agent could not read or understand. Read this section before relying on the report.

## Limits

- A read-only review can miss issues that only appear at runtime, and it can report false positives.
- Scores describe the vector chosen by the agent. Check the validation of each finding before you set priorities.
- In assisted mode, questions left unanswered appear as open items in the report.
- Without the ability to run the calculator, the agent reports the vector and marks the score "not computed". It never computes a score by hand.
- Each agent reads its instruction file in its own way. Check your agent's documentation if the skill does not load.

## Repository layout

```
AGENTS.md                          Shared instructions (source of truth)
CLAUDE.md                          Imports AGENTS.md for Claude Code
skill/SKILL.md                     Claude Code skill (with frontmatter)
skill/scripts/cvss31.py            Deterministic CVSS 3.1 base score calculator
.github/copilot-instructions.md    Copilot legacy path (copy of AGENTS.md)
.cursor/rules/sherlock-hunter.mdc  Cursor rule (copy of AGENTS.md)
scripts/sync.sh                    Regenerates the copies from AGENTS.md
tests/test_cvss31.py               Tests for the calculator, with FIRST reference vectors
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. To report a security problem in the skill itself, read [SECURITY.md](SECURITY.md).

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT. See [LICENSE](LICENSE).
