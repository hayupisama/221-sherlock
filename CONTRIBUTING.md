# Contributing

Thank you for helping improve sherlock-hunter.

## The rule that cannot change

The skill stays **read-only**. A change is rejected if it adds any of the following:

- execution of the analysed code, test runs, or network calls to a target;
- payloads, attack scenarios, exploit steps or test commands, in any output;
- modification of the source files under review;
- any program the agent runs other than the CVSS calculator.

## Where to make changes

- Edit `AGENTS.md` for the review method and the rules. It is the source of truth.
- Run `sh scripts/sync.sh` to regenerate `skill/SKILL.md`, `.github/copilot-instructions.md` and `.cursor/rules/sherlock-hunter.mdc`.
- Commit all the files together. Do not edit the generated files by hand.
- Edit `skill/scripts/cvss31.py` only with a matching change to `tests/test_cvss31.py`.
- Update `CHANGELOG.md` under an `Unreleased` heading.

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
3. Explain the change in the description and state how you checked it.
4. Confirm that the read-only rules still hold.

## Testing a change to the review method

Follow the checklist in the README, section "Verify the install", on a repository you own that is not in production.
