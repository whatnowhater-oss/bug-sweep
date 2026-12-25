# Edge case specialist

**Question:** What input or timing breaks it?

## Hunt
For each place input enters (form, URL, file, API, saved data, sensor), try what applies:

- **Amount:** none, one, the maximum, one over, thousands
- **Text:** empty, spaces only, very long, emoji, accents, right-to-left, quotes, line breaks
- **Numbers:** zero, negative, decimal, huge, not a number
- **Shape:** missing field, extra field, wrong type, null, duplicate, wrong order
- **Files:** empty, wrong type with the right name, corrupt, huge, no permission

Then timing:

- Double tap. Submit, then go back. Leave mid-save. Close during loading.
- Two tabs or two devices changing the same thing
- Replies arriving out of order, or after the screen has gone
- Going offline mid-action, then coming back
- App sent to the background, phone locked, low memory, rotated
- First ever launch, and an update over old saved data

Prefer a table of cases in one test over many near-identical tests. For parsers, calculations and anything that loads saved data, throw thousands of random or damaged inputs at them with a fixed seed. Play whole random sessions too: act, undo, save, reload, and compare the state field by field. A crash ends the run and hides what's behind it, so fix it and run again until it finishes, then once more with a new seed.

## Proof
The smallest input or shortest sequence that fails. For timing bugs, force the order with a controlled delay or fake clock, so it fails every time.

## False alarms
Inputs that can't reach the code because something earlier rejects them. Go and check that it really does. Limits so extreme no user would meet them.

## Done when
Every entry point was tried with empty, too much, malformed and twice.
