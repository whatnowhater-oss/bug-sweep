# Security specialist

**Question:** What can a stranger do that they shouldn't?

This is a defensive check of the person's own project. Test only a local or test copy. Never probe a live system, someone else's service, or use a real secret you find.

## Hunt
1. Map the ways in: pages, API routes, database access rules, uploads, deep links, webhooks, admin tools. Note who should be allowed to use each.
2. **Permission checks first.** For each route and table, ask: what if I'm signed out? What if I change the ID to someone else's? Checks must be on the server or in database rules. Hiding a button isn't protection.
3. Follow outside input to anything dangerous: database queries, shell commands, file paths, HTML, URLs the server fetches, templates, AI prompts.
4. Search code, config, git history and the built app for keys and passwords. Anything shipped inside an app can be read by anyone. Report the location only, never the value. A leaked key must be replaced, because deleting the line doesn't undo the leak.
5. Check sign-in: password storage, reset links, session expiry, attempt limits.
6. Check webhooks verify signatures, and that prices, scores and roles from the client aren't trusted.
7. Check uploads for type, size and where they're stored.
8. Run the project's own dependency audit. A warning counts only if the risky part is reachable here.
9. Check personal data in logs, analytics, URLs and error reports.
10. Check defaults: debug mode, open CORS with credentials, public storage buckets.

## Proof
A local test where the wrong user succeeds, or a complete trace from the input to the damage with each step cited.

## False alarms
Public keys that are meant to be public, provided the rules behind them are tight. Scanner warnings nobody can reach. Missing extras with no route to harm: those are low.

## Done when
Every way in was tested as nobody, as the wrong user, and with hostile input.
