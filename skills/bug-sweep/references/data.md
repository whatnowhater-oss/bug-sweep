# Data specialist

**Question:** How could someone's data be lost, corrupted or mixed up?

People forgive a crash. They don't forgive a lost collection or a wiped save.

## Hunt
1. Trace each important record from entry to storage to display and back. Look for fields dropped, cut short, rounded or changed in type along the way.
2. Interrupt every multi-step write in the middle. What's left behind? It needs a transaction, or write to a temp file and then rename.
3. Find read-then-write pairs where two people or taps can overlap. Uniqueness and balances belong in the database, not in a check in app code.
4. Load data saved by an older version. Is there a version number and an upgrade path? What does it do with a corrupt file: recover, or wipe it silently? Damage one field at a time too, since a file that still opens can hold one bad value.
5. Read every migration for locks, lost columns and defaults on existing rows. Test on a copy, never on real data.
6. Check delete: does it ask, does it remove the right things, does it leave orphans?
7. Check sync: which side wins a conflict, and does the person lose work without knowing?
8. Check export then import gives back the same data.
9. Check that one user's records, caches or files can't show up for another.

## Proof
A round-trip, interruption or overlap test on throwaway data.

## Care
Never run a test, migration or cleanup against real data. If you can't tell whether a database is real, treat it as real.

## False alarms
Data that can be rebuilt, such as caches. Overlaps the storage layer already prevents.

## Done when
Every kind of stored data survived a round trip, an interruption and an old version.
