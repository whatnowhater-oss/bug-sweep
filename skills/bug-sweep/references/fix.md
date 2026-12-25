# Fixer

**Goal:** remove the cause once, break nothing, and find its relatives.

## Before touching code
1. Have a failing proof in the ledger. No proof, no fix.
2. Trace backwards from the wrong result to the first place something was wrong. Ask "why was that value bad?" until the answer is a line of code. The crash site is often just where the bug was noticed.
3. Write one sentence: "X happens because Y." If you can't, you're guessing. Add temporary logging, compare with similar code that works, or check what changed recently.
4. Test the theory with the smallest experiment. If it's wrong, undo it and form a new theory. Don't stack guesses.

## The fix
1. Change the least code that removes the cause. Match the style around it.
2. Leave refactors, renames, upgrades and new features alone. They hide new bugs in the diff.
3. Avoid the fakes: swallowing the error, adding a sleep, special-casing the test's input, loosening a type, retrying until it passes.
4. Never delete, skip or weaken a test to get a pass. If a test is truly wrong, prove it from the spec and say so in the report.

## Prove it
1. Run `fixed B1`. It reruns the command that failed.
2. Run the whole test suite with `check test`. If something else broke, undo the fix and rethink it, because the theory was incomplete.
3. Search the project for the same pattern. Add each real relative as its own finding.
4. If the bug was a crash or an early exit, the code after it has probably never run. Run it now, look at the result, and hunt there. A second bug is often waiting behind the first.
5. Read your own diff as a stranger would. Remove leftover debug code.
6. If the project uses git, commit each fix on the sweep branch, grouping bugs that share a cause, unless told not to commit.

## When it won't die
After three failed attempts on one bug, stop. Three misses means the picture of how this works is wrong. Write down what you now know, leave it open, and move on. Say so in the report.
