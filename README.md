# sherlock-hunter

Read-only defensive code review skill for AI coding agents. It reads services, gateways, endpoints and business rules, then produces an HTML report with CVSS 3.1 scores and a private markdown cache. It runs no tests and sends no requests.

## Files by agent

| Agent | File to install | Where it goes |
|---|---|---|
| Claude Code (skill) | `skill/SKILL.md` | `.claude/skills/sherlock-hunter/SKILL.md` (project) or `~/.claude/skills/sherlock-hunter/SKILL.md` (all projects) |
| Claude Code (instructions) | `CLAUDE.md` | Repository root, imports `AGENTS.md` |
| Codex, Cursor, GitHub Copilot, and other AGENTS.md readers | `AGENTS.md` | Repository root |
| GitHub Copilot (legacy path) | `.github/copilot-instructions.md` | `.github/` |
| Cursor (rule) | `.cursor/rules/sherlock-hunter.mdc` | `.cursor/rules/` |
| Gemini CLI, Aider, others | `AGENTS.md` | Configure the agent to read `AGENTS.md`, see its documentation |

## Install

1. Clone this repository.
2. From your target repository, copy the files for your agent (see the table above). Example for Claude Code, project scope:

   ```bash
   mkdir -p .claude/skills/sherlock-hunter
   cp /path/to/221-sherlock/skill/SKILL.md .claude/skills/sherlock-hunter/SKILL.md
   ```

3. For Codex, Cursor or Copilot, copy `AGENTS.md` to the repository root:

   ```bash
   cp /path/to/221-sherlock/AGENTS.md ./AGENTS.md
   ```

4. Restart the agent so it loads the new instructions.

## Test

Run the test on a repository you own that is not production, or on a public open-source project you clone locally. Do not point the agent at any live system.

1. Start a new session in the test repository.
2. Ask: "Run sherlock-hunter in assisted mode on this repository."
3. Answer the agent's questions one at a time.
4. Check the result against this list:
   - [ ] The agent asked for the mode, or stated which mode it used.
   - [ ] It created a `.revue-cache/` folder outside the source tree.
   - [ ] It produced one `report-review-<repo>-<date>.html` file.
   - [ ] Each finding shows a CVSS 3.1 score with its full vector, a certainty level, a path, an impact and a fix.
   - [ ] No finding contains an attack scenario, a payload or a test command.
   - [ ] No secret value appears in the output.
   - [ ] The agent made no network request and ran no application or test code. Only a local CVSS calculation is allowed.
5. If any box is unchecked, do not use the skill on that repository. Open an issue with the agent name and the failing item.

## Scope and safety

- Read-only: the skill never executes application code or sends requests.
- Output: the HTML report is the only deliverable. The cache stays private to the agent.
- Scope: review only the repositories you provide.

## License

MIT. See `LICENSE`.
