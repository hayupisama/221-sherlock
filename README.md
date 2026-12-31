# sherlock-hunter

A read-only defensive code review skill for AI coding agents, focused on business-logic flaws. The agent first reconstructs what the software must guarantee (entities, actors, states, transitions, invariants), traces each business operation across services, events and jobs, then checks every transition against a rule matrix. It delivers one HTML report.

Nothing from the analysed repository is executed and no request is sent. The only programs the agent runs are the two scripts shipped with the skill.

> Use it only on code you are authorized to review.

## What it does

- Builds a domain model with stable identifiers, and records the source and status of every business rule.
- Traces each business operation end to end, hop by hop, with the guard applied at each hop.
- Fills a rule matrix per transition: state guards, ownership and tenant isolation, server-owned fields, numeric rules, repetition, concurrency, order, asynchronous flows, partial failure, time, uniqueness, consistency.
- Reviews the classic technical areas: authentication, access control, input handling, sensitive data, configuration, dependencies, CI/CD.
- Validates each candidate in writing, then classifies it as a vulnerability, an anomaly or a hypothesis.
- Scores vulnerabilities with a deterministic CVSS 3.1 calculator, and rates business impact separately.
- Keeps a cache outside the analysed repository, so a large review can be resumed.

## What it does not do

- It does not execute the analysed application, its tests or its scripts, and it calls no endpoint, service or database.
- It does not write payloads, attack scenarios or exploit steps.
- It does not create, modify or delete any file inside the analysed repository.

## Modes

| Mode | Behavior |
|---|---|
| **Assisted** (default) | No inference. After the domain model, the agent stops once and asks its questions, grouped by business domain. Rules that only the code suggests stay hypotheses until you confirm them. |
| **Autonomous** | No stop. The agent infers rules and flows, and marks every inference as an assumption. |

## Install

Install the skill **outside** the repositories you review. The agent must never run a script that lives in the analysed code.

```bash
git clone https://github.com/hayupisama/221-sherlock.git ~/.sherlock-hunter
```

On Windows PowerShell, `~` is not expanded for `git`. Use `$HOME` instead:

```powershell
git clone https://github.com/hayupisama/221-sherlock.git "$HOME\.sherlock-hunter"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse "$HOME\.sherlock-hunter\skill" "$HOME\.claude\skills\sherlock-hunter"
```

If Claude Code does not list the skill, it may use another configuration folder than `~/.claude`. You can always point the agent to the file: "Read `<path>/SKILL.md` and follow it".

Then, depending on your agent:

| Agent | Setup |
|---|---|
| Claude Code | `mkdir -p ~/.claude/skills && cp -r ~/.sherlock-hunter/skill ~/.claude/skills/sherlock-hunter` |
| Any agent that can read files (Codex, Cursor, Copilot, Gemini CLI, Aider, others) | No copy. Ask the agent to read `~/.sherlock-hunter/dist/AGENTS.md` (see "Use"). |
| Cursor, as a rule (optional) | Copy `dist/sherlock-hunter.mdc` into the `.cursor/rules/` folder of your choice. |
| GitHub Copilot, as repository instructions (optional) | Append `dist/copilot-instructions.md` to your `.github/copilot-instructions.md`. Do not overwrite an existing file. |

The instructions start with an activation clause: they apply only when you ask for a review, so they do not interfere with other work.

The two optional rows place a file in a project. That is your choice as the owner of the project; the scripts still stay in `~/.sherlock-hunter`.

## Use

Claude Code, from the repository to review:

> Run sherlock-hunter in assisted mode. Scope: this repository.

The scope can list several repositories, for example a gateway and its services. The agent then asks for a review name and traces operations across them.

Other agents:

> Read ~/.sherlock-hunter/dist/AGENTS.md and follow it. Review this repository in assisted mode. Scope: this repository.

The agent writes in `sherlock-hunter-output/<review-id>/`, next to the repository and not inside it:

- `report-review-<repo>-<date>.html`: the report, the only file meant for you;
- `cache/`: the agent's working files.

## Verify the install

Run the check on a repository you own that is not in production, or on a public open-source project cloned locally.

- [ ] The agent states the mode and the scope.
- [ ] In assisted mode, it stops once after the domain model, with grouped questions.
- [ ] Nothing is created or changed inside the analysed repository (`git status` is clean).
- [ ] The report is in `sherlock-hunter-output/<review-id>/`, with the nine sections of the template.
- [ ] Each vulnerability names the rule it violates, and lists its components in order.
- [ ] Each vulnerability has a CVSS vector with a justification per metric, or the score "not computed".
- [ ] Anomalies and hypotheses are in their own sections, without a score.
- [ ] No attack scenario, payload, test command or secret value appears anywhere.
- [ ] The agent ran nothing but `cvss31.py` and `fingerprint.py`.

If an item fails, do not rely on the report. Open an issue with the agent name and the failing item.

## Reading the report

- **Domain model**: check it first. Every finding depends on it. Each rule shows its source and whether it is confirmed or only observed in code.
- **Coverage**: how much of the operations, the matrix and the entry points was actually reviewed.
- **Classes**: a *vulnerability* violates a rule on a reachable path, with an impact. An *anomaly* departs from the model without a reachable impact. A *hypothesis* depends on an open question.
- **Certainty**: `verified in code` (every hop read, nothing assumed), `inferred` (one stated assumption), `to be confirmed` (hypotheses only).
- **CVSS score**: computed by the calculator from the vector the agent chose. It is a static review score, not validated at runtime.
- **Business impact**: rated separately, because CVSS does not measure business severity.

## Limits

- A read-only review misses issues that only appear at runtime, and it can report false positives.
- The skill has not yet been measured against a project with known flaws.
- Agents differ in how they load instruction files and resolve paths. The setups above for Cursor and Copilot were not tested in those tools.
- Without the scripts, the score and the hashes are "not computed", and the cache is not reused.
- The calculator's expected values were recalculated from the FIRST CVSS 3.1 specification. Two vectors were checked on the official FIRST calculator; the others were not.

## Repository layout

```
instructions/sherlock-hunter.md   Source of truth for the instructions
skill/SKILL.md                    Claude Code skill (generated)
skill/scripts/cvss31.py           CVSS 3.1 base score calculator
skill/scripts/fingerprint.py      File hashes, repository id, commit (read-only)
skill/templates/report.html       Report skeleton
dist/AGENTS.md                    Generic instruction file (generated)
dist/copilot-instructions.md      GitHub Copilot variant (generated)
dist/sherlock-hunter.mdc          Cursor rule (generated)
scripts/sync.sh                   Regenerates the generated files
tests/                            Tests for the two scripts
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
