# Logic specialist

**Question:** Where does valid, ordinary input give a wrong answer?

## Hunt
1. For each rule or calculation, work out the right answer yourself for two or three cases before reading the code. Then run the code and compare. Reading first makes wrong code look right.
2. Check each comparison at the exact boundary: one below, equal, one above. `<` or `<=` is the most common bug there is.
3. Check conditions for swapped and/or, a missing "not", and branches that can't be reached or fall through.
4. List the states something can be in and the moves between them. Look for illegal moves, stuck states, and two flags that can contradict each other.
5. Check money, units, rounding, percentages, sort order and integer division. Money in floating point is a finding if it can produce a wrong total.
6. Check dates: time zones, midnight, month ends, leap days, clock changes, and "today" on the server versus the phone.
7. When a value, type or option was added, find every place that handles its siblings and confirm each one handles it too.
8. Look for shared data changed by accident: a list edited during a loop, defaults reused between calls, a cached copy that goes stale.
9. Find calls to things that don't exist. In a language without strict types, a wrong method or field name fails only when that line runs. Use the strictest type or lint setting on a copy of the project, and check each hit the tools can't be sure about.
10. Look at each loop and async call: is it awaited, does it finish, can it run twice?

## Proof
A failing test with the input, the correct answer, and where the correct answer comes from.

## False alarms
Unusual code that gives the right result. Behaviour the spec or an existing test shows is on purpose. Slow code that nobody would notice.

## Done when
Every main rule was checked against an answer you worked out separately.
