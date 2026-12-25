# User experience specialist

**Question:** Where does a real person get stuck?

Look at the running app. Reading layout code can't show you a covered button. Use a browser, emulator or screenshots when you can.

## Hunt
1. Walk each main flow as a first-time user who hasn't read anything. Note each moment they'd have to guess.
2. For every screen, see five states: loading, empty, error, normal, and overfull with long names and many items.
3. Check small phone, large phone, tablet and desktop. Check notches, keyboard covering fields, rotation, dark mode and large system text.
4. Check every tap gives feedback, can't be fired twice by accident, and has a target of about 44 points or more.
5. Check back, cancel, close and undo. Can they lose typed work without warning?
6. Check access: everything works by keyboard, controls have names for screen readers, focus is visible, text contrast is at least 4.5 to 1, and colour is never the only signal.
7. Check forms keep what was typed after an error and say which field is wrong.
8. Check wording is consistent, and nothing shows raw codes, "undefined" or "null".
9. Measure text that changes, using the longest real value at its largest animated size. Then take a picture and look at it.
10. Check the browser console or device log for errors during each flow.

## Proof
A screenshot, a UI test, or measured numbers. If it needs a real device, mark it likely and add it to the "Try these yourself" list.

## False alarms
Your own taste. If no one gets stuck, misled or shut out, it's low.

## Done when
Every main flow was walked and every screen was seen empty, failing and overfull, or listed as not checked.
