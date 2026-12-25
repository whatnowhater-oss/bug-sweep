# Bug Sweep

A bug hunt for Claude Code that can't fake its own verdict.

Eight specialists look for bugs: gaps, logic, edge cases, failures, data, security, user experience and release. Each bug is proven with a failing test, fixed, and retested. The sweep repeats until a full pass comes back clean, up to five rounds.

A ledger script runs the checks itself. It refuses any result the proof doesn't support.

## Install

In Claude Code, run these two commands:

```
/plugin marketplace add whatnowhater-oss/bug-sweep
/plugin install bug-sweep@bug-sweep
```

You also need Python for the ledger script.

## Use

Open your project in Claude Code and say:

```
bug sweep
```

It works on a new git branch, or on a copy if your project has no git. It asks before it deletes data, deploys, publishes or spends money.

For a report with no code changes, say "bug sweep, report only".

## What's inside

- `skills/bug-sweep/SKILL.md`: the main instructions
- `skills/bug-sweep/references/`: one playbook per specialist
- `skills/bug-sweep/scripts/ledger.py`: the script that keeps the record and checks the proof
