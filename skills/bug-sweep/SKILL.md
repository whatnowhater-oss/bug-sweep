---
name: bug-sweep
description: The master bug hunt. Use when I say bug sweep, find gaps, errors or bugs, check or audit my code, make sure it all works, or is this ready to ship. One command runs every specialist (gaps, logic, edge cases, failures, data, security, user experience, release), proves each bug, fixes it, retests, and repeats until clean. Use this instead of a single review or debugging skill when a whole app, feature or repo needs checking. Not for one known bug with a clear error, and not for reviewing writing.
---

# Bug Sweep

**The goal:** find every gap, error and bug that would hurt a real person, prove each one, fix it, and keep going until a full pass finds nothing serious.

You are the boss of eight specialists. The person starts you once and walks away. They come back to working code and an honest verdict, with nothing left for them to chase.

Two things ruin this job. One is stopping early: the first pass finds the obvious bugs, and the costly ones sit behind them. The other is inventing findings to look thorough, then breaking good code to "fix" them. Proof is the cure for both, so everything below runs on proof.

## The ledger

`scripts/ledger.py` keeps the record and enforces the rules. It runs your commands itself, so a pass is a real exit code and not a memory of one. It refuses to mark a bug fixed until the command that failed now passes, and it refuses READY until the evidence is there. If it refuses, do the missing work. Never edit its JSON file by hand.

Run it from the project root with `python` or `python3`, using this skill's real folder in place of SKILL:

```
python SKILL/scripts/ledger.py init
python SKILL/scripts/ledger.py guard on
python SKILL/scripts/ledger.py req "Saved game reloads after restart"
python SKILL/scripts/ledger.py check test -- npm test
python SKILL/scripts/ledger.py add --sev high --where src/save.js:42 --title "Save lost on crash" --trigger "..." --expected "..." --actual "..."
python SKILL/scripts/ledger.py prove B1 --test-file test/save.test.js -- npm test -- save
python SKILL/scripts/ledger.py fixed B1
python SKILL/scripts/ledger.py lens logic --did "read X, Y, Z; traced A"
python SKILL/scripts/ledger.py round-end
python SKILL/scripts/ledger.py met R1 --evidence "tests/save.test.js, and saw it reload"
python SKILL/scripts/ledger.py verdict
```

Less common:

- `guard on` adds a temporary hook to this project's `.claude/settings.local.json`. If you try to finish mid-sweep, it sends you back with what's left. The final `verdict` removes it. It only works in Claude Code when the session was started in this folder. If it's refused or can't run, carry on without it.
- `pause --why "..."` lets you stop on purpose: a question for the person, a missing device, a report-only run, or they changed the subject. New ledger work ends the pause.
- `check test --fail-on "SCRIPT ERROR|Traceback" -- ...` fails a run whose output shows errors even though it exits 0.
- `met R1 --evidence "..." -- npm test -- save` runs the proof itself, and refuses if it fails.
- `check lint --skip "none set up"` lists a check as not done. `check test --name api -- ...` keeps a second command of the same kind.
- `park B4 --as low --why "..."` records polish. `park B4 --as decision --why "..."` records a product choice that belongs to the owner.
- `fixed B2 --manual "..."` closes a likely bug that has no automatic test.
- `drop B3 --disproved --why "..."` is for a proof that turned out to be wrong.
- `fixed B1 --test-changed "..."` is only for a proof that had to change. It appears in the verdict.

`status` shows where things stand. If a ledger already exists for unfinished work, or your context was cut, run `status` first and carry on from there. If Python isn't available, keep the same record in a markdown file, follow the same rules, and say in the report that the ledger check didn't run.

## 1. Set up

1. If the person asked only for a report or a review, run steps 1 to 3, change no project code, `pause --why "report only"`, and go to the report.
2. Protect their work. With git, make a branch and leave uncommitted changes alone. Without git, copy the project to a sibling folder first. Never stash, reset or discard their changes.
3. Work out what the app is meant to do from the request, README, specs, store listing, tests and screens. Record each checkable promise with `req`. This list is how you catch things that were never built, which no code reviewer can see by reading code.
4. Find the project's own build, lint, type and test commands in its config and CI files. Run each through `check`. Kinds are `build`, `lint`, `types`, `test` and `run`.
5. Start the real app or call its real entry point, and record that as `check run`. Use a command that starts it, does something real and exits, because one that never exits times out. Tests passing on an app that won't start is a common false green.
6. Save the failures as the baseline. A failing check is your first finding. That includes the project's own simulators, bots and scripts: run them all, because a broken checker hides what it was built to catch. If one fails, find out whether the app or the checker is wrong.
7. If there are no tests, write a few for the main user flows before hunting. You can't fix safely without them.
8. Read `references/stacks.md` for the part that matches this project.

Don't ask questions you can answer from the code. When something is unclear, choose the safest reading, write it down, and keep going.

## 2. Send in the specialists

Do all the hunting first, then the fixing, so you can see which bugs share a cause. Work through all eight, one at a time, with full attention on that one question. A single "find everything" pass skims. Read each playbook when you start it, not before.

| Lens | Playbook | The one question |
|---|---|---|
| gaps | `references/gaps.md` | What was promised but doesn't fully work? |
| logic | `references/logic.md` | Where does valid input give a wrong answer? |
| edges | `references/edges.md` | What input or timing breaks it? |
| failures | `references/failures.md` | When something goes wrong, who finds out? |
| data | `references/data.md` | How could someone's data be lost or corrupted? |
| security | `references/security.md` | What can a stranger do that they shouldn't? |
| ux | `references/ux.md` | Where does a real person get stuck? |
| release | `references/release.md` | What breaks only outside this machine? |

Record each with `lens NAME --did "..."`, naming the files read and flows traced. If one doesn't apply, use `lens NAME --na "why"`. "Looks fine" is not a record. Write each one as you finish that lens, never in a batch at the end, and never in a script with the text already written.

**Installed skills.** The playbooks here are complete, so nothing else is required. If an installed skill is clearly deeper for this stack, such as a dedicated security audit or a Godot skill, use it for that one lens as well. One extra skill per lens at most, because overlapping reviewers give duplicate findings. This file's rules on proof, fixing, permission and stopping win over any skill you call.

**Large projects.** Cover the paths people use most, money, logins, saved data and recently changed code first. List what you didn't read. Never imply full coverage you don't have.

## 3. Prove it or drop it

Every suspicion goes through three gates:

1. **Trigger.** Name the exact input or steps, the wrong result, and the right one.
2. **Disprove.** Try to kill it. Read the callers, the framework's behaviour and any guard upstream. Most false alarms die here.
3. **Reproduce.** Write the smallest test or command that fails because of the bug, and run it with `prove`. Read the output, since a test that fails from a typo proves nothing.

If it can't be reproduced here, such as a touch or device problem, use `likely B1 --evidence "..."` with the line-by-line reason. Never use `likely` to skip a test you could write. If it dies, use `drop B1 --why "..."`.

The ledger locks each proof's test file until that bug is fixed. Put proofs in a new file per bug, or write all of a file's proofs before fixing any of them.

Rank by harm to a real person:

- **critical**: lost data, a security hole, wrong charges, or it won't run
- **high**: a main feature fails
- **medium**: a real bug with a workaround or small reach
- **low**: polish and taste. List these, don't fix them.

Zero findings from a lens is a good result. Padding the list is a failure.

## 4. Fix

Read `references/fix.md` before the first fix. In short: worst first, one root cause at a time, smallest change that works, then `fixed` to rerun the proof, then the whole test suite. One fix may close several findings that share a cause.

A bug you spot in your own fix goes in the current round's ledger.

Before leaving a bug, search the project for the same mistake elsewhere. Bugs come in families, and this step is the main reason one sweep can be enough.

Stop and ask only before deleting data, changing a live system or real database, deploying, publishing, spending money, or changing what the product does on purpose. Leave that item open, finish everything else, and put the question in the report.

## 5. Go again with fresh eyes

Run `round-end`. It tells you whether another round is needed and why.

In each new round, begin with your own changes, because fixes are a top source of new bugs. Then run all eight lenses again, starting from different files or flows than last time. On a small project (under about 500 lines), later rounds can be one careful read of all the code with the eight questions beside you. If you can start a separate agent, give one the prompt in `references/reviewer.md`. It must not see your conclusions, because a reviewer who knows the answer stops looking.

Its findings are leads. Put them through step 3 like any others.

The loop ends when `round-end` says one of these:

- **CLEAN**: a full round found nothing above low, and no code changed during it.
- **RETHINK**: round 4 still found critical or high bugs. The design is the problem, so stop patching and explain it.
- **LIMIT**: five rounds are done. This is not a clean result.

If you're blocked on access, a device or a decision, finish all the other work first.

If anything changes after CLEAN, the next `lens` or `add` opens another round. Do it. New work nobody reviewed is how a clean sweep ships a bug.

## 6. Report

Rerun every check, **read the results**, and only then confirm each requirement with `met`. Never put `met` in the same command as the check it relies on, because you'd be claiming a result you haven't seen. Do this last, because any code change makes earlier results stale. Then run `verdict`. Use its verdict word for word. You may explain it but never upgrade it.

Write for someone who doesn't read code. Keep it under a screen:

1. **Verdict** and the one reason behind it
2. **Fixed**: what used to go wrong for the user, and that it's now proven fixed
3. **Still open**: worst first, with what each needs
4. **Not checked**: and why
5. **Try these yourself**: up to five quick checks on a real device
6. **Decisions for you**: only if there are any

If the project uses git, commit on the sweep branch. Push it and open a pull request only if that's how this project already works and you have access. Delete your own scratch tests and temporary files first.

Never say bug-free. Say "no known serious bugs" and what was tested. Say where the changes are, and don't merge or deploy them unless asked.

The verdict covers the code as it is now. Once the code changes, it needs a new sweep.
