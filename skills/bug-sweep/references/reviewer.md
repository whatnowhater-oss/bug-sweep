# Fresh reviewer prompt

Start a separate agent with this. Fill in the brackets. Don't tell it what you found, what you fixed, or that you think it's clean, because that's what makes a reviewer agree.

```
Find what is wrong with this project. Someone else says it works. Assume they missed something.

Project: [path]
What it should do: [requirement list only]
Look hardest at: [the changed files, listed without saying why, plus one area not yet covered]
How to run it: [commands]

Rules:
- Don't change project files. Write any experiments in a temporary folder.
- Use only local or test systems and throwaway data.
- Where the requirements are silent, judge by what a reasonable user would expect.
- For each problem give: file and line, exact trigger, what happens, what should happen, how bad it is for the user, and how you confirmed it.
- Try to disprove each problem before you report it. Drop the ones you can't support.
- Leave out style and preferences.
- Finding nothing is an acceptable answer. If so, list exactly what you read and ran.
- Don't start other agents.
```

Treat the answer as leads. Reproduce each one yourself before you act on it. If the reviewer is wrong, note why with `drop`.

If you can't start an agent, do it yourself: reread the requirements, open the files in a different order, and begin from outputs and work back to inputs.
