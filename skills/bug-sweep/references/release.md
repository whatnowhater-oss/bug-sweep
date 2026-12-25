# Release specialist

**Question:** What works here but breaks everywhere else?

## Hunt
1. Do a clean install and build from a fresh copy using only the README and lock file. Missing files and undeclared dependencies show up here.
2. Make the real release build and run it. Release builds strip, shrink and rename things that debug builds leave alone.
3. List every environment variable and setting the code reads. Is each documented, and does a missing one fail clearly at startup?
4. Search for `localhost`, test keys, test ad units, debug menus, personal file paths and noisy logging.
5. Check file name upper and lower case, path separators and line endings if it's built on one system and run on another.
6. Check CI runs the same checks, and that a failing test truly fails it. Look for `|| true`, continue-on-error and skipped jobs.
7. Check versions: runtime pinned, lock file committed, app version raised.
8. Check speed on the main flow: startup time, memory that keeps growing, a database query inside a loop.
9. Check store and legal needs that apply: permissions explained, privacy policy, account deletion, ad consent, licences for assets. Look up current store rules, because they change. Flag legal questions for the owner instead of deciding them.
10. Check there's a way back if the release goes wrong.

## Proof
A command that fails on the clean copy, or a cited line plus the setting that triggers it.

## False alarms
Problems only on systems the project doesn't support. Newer dependency versions existing isn't a bug.

## Done when
A clean copy built and started in release mode, or you've listed exactly what stopped it.
