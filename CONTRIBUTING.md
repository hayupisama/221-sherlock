# Contributing

Thank you for helping improve sherlock-hunter.

## The rule that cannot change

The skill stays **read-only**. A change is rejected if it adds any of the following:

- code execution, test runs, or network calls to a target;
- payloads, attack scenarios, exploit steps or test commands, in any output;
- modification of source files under review.

## Where to make changes

- Edit `AGENTS.md` only. It is the source of truth.
- Run `sh scripts/sync.sh` to regenerate `skill/SKILL.md`, `.github/copilot-instructions.md` and `.cursor/rules/sherlock-hunter.mdc`.
- Commit all the files together. Do not edit the generated files by hand.
- Update `CHANGELOG.md` under an `Unreleased` heading.

## Pull requests

1. Open an issue first for any change in behavior or output format.
2. Keep each pull request to one topic.
3. Explain the change in the description and state how you checked it.
4. Confirm that the read-only rules still hold.

## Testing a change

Follow the checklist in the README, section "Verify the install", on a repository you own that is not in production.
