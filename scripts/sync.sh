#!/usr/bin/env sh
# Regenerates the distributed files from instructions/sherlock-hunter.md,
# the source of truth. Run it after every change to that file, then commit
# all the files together.
set -eu
cd "$(dirname "$0")/.."

SRC=instructions/sherlock-hunter.md
# Keep the description free of double quotes: it is written as a quoted YAML string.
DESC='Read-only defensive code review focused on business-logic flaws, with a domain model, operation tracing, a rule matrix and an HTML report with CVSS 3.1. Use when the user asks for a sherlock-hunter review or a read-only security or business-logic review of a repository. No testing, no attacks.'

mkdir -p dist skill

# Claude Code skill: frontmatter, then the shared body.
{
  printf '%s\n' '---'
  printf '%s\n' 'name: sherlock-hunter'
  printf '%s\n' "description: \"$DESC\""
  printf '%s\n' '---'
  printf '\n'
  cat "$SRC"
} > skill/SKILL.md

# Generic instruction file for agents that read AGENTS.md or any Markdown file.
cp "$SRC" dist/AGENTS.md

# GitHub Copilot: plain copy.
cp "$SRC" dist/copilot-instructions.md

# Cursor rule: frontmatter, then the shared body.
{
  printf '%s\n' '---'
  printf '%s\n' "description: \"$DESC\""
  printf '%s\n' 'alwaysApply: false'
  printf '%s\n' '---'
  printf '\n'
  cat "$SRC"
} > dist/sherlock-hunter.mdc

echo "Synchronized: skill/SKILL.md, dist/AGENTS.md, dist/copilot-instructions.md, dist/sherlock-hunter.mdc"
