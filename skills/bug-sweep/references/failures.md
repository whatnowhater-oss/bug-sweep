# Failure specialist

**Question:** When something goes wrong, who finds out?

The worst failure is the quiet one: the app says "Saved" and it wasn't.

## Hunt
1. Read every catch, except, rescue, fallback and default. For each, ask what happens to the person when it fires. Empty catches, log-and-continue, and returning an empty list on error all hide failures as success.
2. List every outside call: network, file, database, ad, payment, permission. For each, find the timeout, the failure path, and what the user sees. Missing timeouts hang forever.
3. Check HTTP calls look at the status. Many clients treat a 500 as success.
4. Check retries: they need a limit and a growing wait, and must not repeat something that charges, sends or creates twice.
5. Check async work that isn't awaited, and rejections nobody catches.
6. Check cleanup on failure: locks, temp files, spinners, disabled buttons, half-made records.
7. Check messages say what happened and what to do next, without exposing internals.
8. Break things on purpose: kill the network, return a 500, return garbage, fill the disk, deny the permission.

## Proof
A test that forces the failure and shows the wrong outcome, such as success shown when the save failed.

## False alarms
An error the caller or framework already handles properly. Follow it up before reporting. Optional extras, like analytics, that are meant to fail quietly.

## Done when
Every outside call was checked for slow, failed and garbage replies.
