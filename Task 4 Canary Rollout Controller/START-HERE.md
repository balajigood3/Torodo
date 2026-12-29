# Start here: Task 4, Canary Rollout Controller

This is all you need for your certificate. `README.md` describes the full project. It is optional, for those who want to do more.

## Steps

1. **Understand the idea.** A new version first goes to a few users only. If they see more errors, it goes back. This is called a canary release. Open canary_runs.csv, canary_metrics.csv and outcomes.csv in the folder history.
2. **Look at one release.** Take run R01. For each minute, work out the share of errors (errors_5xx / requests) for the old and for the new version.
3. **Draw it.** Draw both lines in one chart. Do the same for one run that was bad in outcomes.csv.
4. **Write a rule.** For example: stop when the new version has more than twice as many errors as the old one, and at least 200 requests. Write it as a Python function.
5. **Try it on all runs.** Let your function go through all 40 runs, minute by minute, and say "stop" or "go on".
6. **Count the mistakes.** Compare with outcomes.csv. How many bad releases did you stop? How many good ones did you stop by mistake?
7. **Make it better.** Change your limits at least three times and write down both numbers each time. Choose the best rule.
8. **Test and explain.** Write three tests with small made-up numbers. On one page: your rule in plain words, its mistakes, and what a person must still decide.

## What you submit

- One public GitHub link with the code, the two charts, the table of your limits, the three tests and the one-page text

Write this title at the top of your work: **Task 4: Canary Rollout Controller**

Paste one link that opens without signing in into Task 4 on your Torodo dashboard. More links go into the note for your reviewer.

## What your reviewer looks for

- The rule was tried on all 40 runs.
- The table shows both kinds of mistakes for each limit.
- Three tests pass.
- The text explains the rule in plain words.
