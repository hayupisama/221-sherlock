# Contributing

Thank you for helping improve sherlock-hunter.

## The rule that cannot change

The skill stays **read-only**. A change is rejected if it adds any of the following:

- execution of anything from the analysed repository, or network calls to a target;
- payloads, attack scenarios, exploit steps or test commands, in any output;
- writes inside the analysed repository;
- a program the agent may run, other than a read-only script shipped in `skill/scripts/` and covered by tests.

## Where to make changes

- Edit `instructions/sherlock-hunter.md` for the method and the rules. It is the source of truth.
- Run `sh scripts/sync.sh` to regenerate `skill/SKILL.md` and the `dist/` files. Do not edit generated files by hand.
- Change a script in `skill/scripts/` only with a matching change to its tests.
- If you change the report sections, change `skill/templates/report.html` and the "Report" section together.
- Update `CHANGELOG.md`.

Do not add an `AGENTS.md`, a `CLAUDE.md` or agent rule files at the root of this repository: they would apply the review rules to people working on the skill.

## Before a pull request

```bash
python3 -m unittest discover -s tests -v
sh scripts/sync.sh
git status
```

The generated files must be unchanged after `sync.sh`. If they change, commit the result.

## Pull requests

1. Open an issue first for any change in behavior or output format.
2. Keep each pull request to one topic.
3. Explain the change and state how you checked it.
4. Confirm that the read-only rules still hold.

## Checking a change to the method

Follow the checklist in the README, section "Verify the install", on a repository you own that is not in production.
