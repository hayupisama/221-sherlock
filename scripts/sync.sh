#!/usr/bin/env sh
# Regenerates the derived instruction files from AGENTS.md, the source of truth.
# Run it after every change to AGENTS.md, then commit all the files together.
set -eu
cd "$(dirname "$0")/.."

# Claude Code skill: frontmatter, then the shared body.
{
  printf '%s\n' '---'
  printf '%s\n' 'name: sherlock-hunter'
  printf '%s\n' 'description: Read-only defensive code review of services, gateways, endpoints and business rules. Produces an HTML report with CVSS 3.1 scores and a markdown cache. No testing, no attacks.'
  printf '%s\n' '---'
  printf '\n'
  cat AGENTS.md
} > skill/SKILL.md

# GitHub Copilot legacy path: plain copy of the shared body.
cp AGENTS.md .github/copilot-instructions.md

# Cursor rule: frontmatter, then the shared body.
{
  printf '%s\n' '---'
  printf '%s\n' 'description: Read-only defensive code review with business rules, CVSS 3.1 HTML report. No testing, no attacks.'
  printf '%s\n' 'alwaysApply: false'
  printf '%s\n' '---'
  printf '\n'
  cat AGENTS.md
} > .cursor/rules/sherlock-hunter.mdc

echo "Synchronized: skill/SKILL.md, .github/copilot-instructions.md, .cursor/rules/sherlock-hunter.mdc"
