# sherlock-hunter

A read-only defensive code review skill for AI coding agents. It reads the code of a repository (services, gateways, endpoints, business rules) and reports likely security flaws and business-logic defects. Each finding gets a CVSS 3.1 score and is written to an HTML report.

Nothing is executed and no request is sent. The skill reads code and configuration only.

> Use it only on code you are authorized to review.

## What it does

- Maps each service, gateway and endpoint: role, inputs, outputs, data handled, and who can call what.
- Lists the business invariants, for example "a user can only modify their own resources".
- Reviews authentication, sessions, access control, business logic, input handling, sensitive data, CORS and headers, dependencies (lock files only), and CI/CD workflows.
- Checks each candidate finding before reporting it: is the input controlled by a third party, is the code reachable, what is the blast radius.
- Writes one HTML report per review: CVSS 3.1 score with full vector, certainty level, code path, impact, and recommended fix.
- Keeps a private cache keyed by file hash, so a large project can be reviewed again without re-reading unchanged files.

## What it does not do

- It does not execute application code, run tests, or call any endpoint, service, gateway or database.
- It does not write payloads, attack scenarios or exploit steps, in any output.
- It does not modify source files.

## Modes

| Mode | Behavior |
|---|---|
| **Assisted** (default) | No inference. Every unknown becomes a question, asked one at a time. |
| **Autonomous** | The agent infers roles, business rules and data flows. Each inference is marked "inferred". |

## Install

Clone the repository, then copy the file that matches your agent into your project.

| Agent | File in this repository | Destination in your project |
|---|---|---|
| Claude Code (skill) | `skill/SKILL.md` | `.claude/skills/sherlock-hunter/SKILL.md` |
| Claude Code (instructions) | `CLAUDE.md` | `CLAUDE.md` (imports `AGENTS.md`) |
| Codex, Cursor, GitHub Copilot, other AGENTS.md readers | `AGENTS.md` | `AGENTS.md` |
| GitHub Copilot (legacy path) | `.github/copilot-instructions.md` | same path |
| Cursor (rule) | `.cursor/rules/sherlock-hunter.mdc` | same path |
| Gemini CLI, Aider, others | `AGENTS.md` | configure the agent to read `AGENTS.md` |

Claude Code, project scope:

```bash
git clone https://github.com/hayupisama/221-sherlock.git
mkdir -p /path/to/your-repo/.claude/skills/sherlock-hunter
cp 221-sherlock/skill/SKILL.md /path/to/your-repo/.claude/skills/sherlock-hunter/SKILL.md
```

AGENTS.md readers:

```bash
cp 221-sherlock/AGENTS.md /path/to/your-repo/AGENTS.md
```

For Claude Code across all projects, copy `skill/SKILL.md` to `~/.claude/skills/sherlock-hunter/SKILL.md`.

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
- [ ] Each finding has a CVSS 3.1 score with its full vector, a certainty level, a path, an impact and a fix.
- [ ] No finding contains an attack scenario, a payload or a test command.
- [ ] No secret value appears in the output.
- [ ] No network request was made, and no application or test code was run. Only a local CVSS calculation is allowed.

If an item fails, do not use the skill on that repository. Open an issue with the agent name and the failing item.

## Reading the report

- **Domain model summary**: the entities, actors, states and invariants the agent reconstructed. Check it first: every finding depends on it.
- **CVSS score**: estimated from code, not tested. If the agent could not compute it, the report says "not computed". Metrics the code cannot prove are listed as assumptions.
- **Business impact**: rated per dimension (process integrity, data, financial, legal, continuity, affected entities). Use it alongside CVSS, because CVSS does not measure business severity.
- **Certainty level**:
  - `verified in code`: the full code path was read.
  - `inferred`: the finding depends on an assumption.
  - `to be confirmed`: an open question remains.
- **Not covered**: what the agent could not read or understand. Read this section before relying on the report.

## Limits

- A read-only review can miss issues that only appear at runtime, and it can report false positives.
- Scores are estimates. Check them before you set priorities.
- In assisted mode, questions left unanswered appear as open items in the report.
- Without the ability to run a local CVSS calculation, the agent reports the vector and marks the score "not computed".
- Each agent reads its instruction file in its own way. Check your agent's documentation if the skill does not load.

## Repository layout

```
AGENTS.md                          Shared instructions (source of truth)
CLAUDE.md                          Imports AGENTS.md for Claude Code
skill/SKILL.md                     Claude Code skill (with frontmatter)
.github/copilot-instructions.md    Copilot legacy path (copy of AGENTS.md)
.cursor/rules/sherlock-hunter.mdc  Cursor rule (copy of AGENTS.md)
scripts/sync.sh                    Regenerates the copies from AGENTS.md
```

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. To report a security problem in the skill itself, read [SECURITY.md](SECURITY.md).

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT. See [LICENSE](LICENSE).
