# Stack notes

Read only the part that matches. Confirm commands against the project's own config, since versions differ. Look up current official docs when a detail matters.

## Godot
- Run headless: `godot --headless --path .` with the project's own test runner (GUT or GdUnit4). Import assets first on a fresh copy. Use `check ... --fail-on "SCRIPT ERROR"`, because the exit code can still be 0. Importing can rewrite `project.godot` and translation files, so restore those.
- GDScript only finds a missing method when the line runs. On a copy of the project, turn on the `unsafe_method_access` and `unsafe_property_access` warnings and look at every hit on one of the project's own classes.
- Look for: node paths broken by a rename, signals connected twice or never disconnected, nodes used after `queue_free`, code after `await` running when the scene is gone, movement not scaled by `delta`, integer division.
- Saves: written to `user://`, versioned, written safely, tested with a missing and a corrupt file. `res://` is read-only in an exported game.
- Mobile: background and resume, back button, notch, audio focus, ads failing to load, reward given once and only after the reward callback, test ad IDs in debug and real ones in release.
- Export presets and export templates must match the engine version.

## Flutter
- `flutter analyze`, `flutter test`, and a release build for each platform it ships on.
- Look for: `setState` or `context` used after an `await` without a mounted check, controllers and subscriptions not disposed, futures created inside `build`, unawaited futures, overflow with large text.
- Test offline start, kill and restart, and an update over an old local database.

## Supabase
- Row Level Security must be on for every table the app can reach, with rules for read, insert, update and delete. Test as signed out, as user A, and as user B reaching for A's rows.
- The service role key must never be in an app or web bundle. The public key is meant to be public, so the rules carry all the weight.
- Check storage bucket rules, functions marked `security definer`, views that bypass row rules, and indexes on columns used in rules.
- Test migrations on a local or branch database, never the live one.

## Web (JavaScript or TypeScript)
- Use the lock file's package manager. Run types, lint, tests, and the production build, then start that build.
- Look for: missing `await`, effects without cleanup or with stale values, server-only secrets in the client bundle, unescaped HTML, API routes without permission checks, `==` surprises, `JSON.parse` without a guard.
- Drive the main flows in a real browser and read the console.

## Python
- Run the project's tests, linter and type checker in its own environment. Set `PYTHONDONTWRITEBYTECODE=1` so checks leave no `__pycache__` behind.
- Look for: mutable default arguments, bare `except`, `shell=True` with outside input, files without an encoding on Windows, naive datetimes, missing timeouts on requests, float money.

## Automations and scripts
- Do a dry run first. Check running it twice is safe, a half-finished run can resume, failure alerts someone, and secrets come from the environment.
