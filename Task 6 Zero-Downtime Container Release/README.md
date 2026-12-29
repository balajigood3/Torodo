# Task 6: Zero-Downtime Container Release

> **For your certificate you only need the steps in START-HERE.md.** This file describes the full project. It is optional.

Torodo Internship · DevOps · Task 6 · Level: Capstone · about 33 hours

## The situation

The last big release at Kathavan Audio (fictional) took the playlist service away for four minutes at the busiest hour. The team has been afraid of releases ever since, so they release rarely, and each release is bigger and more frightening.

The next one is the hardest so far. The service moves into containers, and the database changes its form while 20 listeners a second are saving and reading.

You get the old and new version, a container file that somebody wrote in a hurry, and a program that plays the listeners and counts every failure. The goal is zero. After that comes a version with a hidden fault, and you will have to notice it, go back and write down what happened.

## What's in the kit

| File | What it is |
| --- | --- |
| `tools/make_2_1.py` | Puts the change of version 2.1 into your own repaired app for the failure drill. |
| `app/v1/app.py` | The version that runs today. |
| `app/v2/app.py` | The new version: length in seconds and a language for each item. |
| `app/v2_1/app.py` | The later version of the supplier, without your repairs. Only for comparing after the drill: do not open it before step 11. |
| `Dockerfile.today` | The container file that somebody wrote in a hurry. |
| `tools/listeners.py` | Pretend listeners that add and read items all the time and count every failure and every wrong answer. Needs only Python 3. |
| `release_rules.md` | Nine rules for the release. **Read this first.** |
| `internship_report_guide.md` | How to write the internship report and slides your college will ask for, with a section-by-section outline. |

## Steps

1. Read release_rules.md. Run version 1.8 and the listeners without containers. Then replace it with 2.0 the simple way, and write down what the listeners see.
2. Read the app and the container file, and list every problem that could hurt a release. Rank them.
3. Fix the app: a real readiness check, a clean stop, settings from the environment and logs to the screen. Write tests.
4. Write a new container file: small, fixed versions, no root, no secret. Compare size and scan results before and after.
5. Put two copies of the app behind a proxy (nginx, Caddy or Traefik). Show that you can restart each copy while the listeners run, with zero failures.
6. Plan the database change as small steps. For each step write down which versions can run, how to go back and what would be lost.
7. Write the in-between versions and the program that fills old rows in small parts. Test every pair of neighbouring versions with the same database.
8. Build the pipeline in GitHub Actions: test, build once, scan, store the image with the commit in its label, and release the same image.
9. Carry out the whole release on your computer while the listeners run. Record the output. Repeat until it shows 0 failed and 0 wrong.
10. Failure drill: make version 2.1 from your own repaired app with tools/make_2_1.py, without looking at what it changes, and release it in the same way. Notice the fault, go back and repair the data. Keep a time line while you work.
11. Add the check that would have stopped version 2.1 before the release.
12. Write the post-mortem without blame: effect on listeners, time line, causes, what went well and five actions with owners.
13. Write the release guide (two pages) for a colleague who has never done it, and let someone try it.
14. Bring your internship report and slides up to date: add a section on this project (what was asked, what you did, the result, what went wrong and what you learned), refresh the introduction and conclusion, and practise the talk. The guide says how the length grows with each project. Follow internship_report_guide.md.

## Deliverables

- Public GitHub repository with the app versions, container files, proxy settings, pipeline, tests and a README
- release_plan.md: each step with versions, way back and possible loss
- listeners_output.txt from the full release, with 0 failed and 0 wrong
- container_report.md: size, scan results and rights, before and after
- post_mortem.pdf (two to three pages) for the version 2.1 drill, with its time line
- release_guide.md and the notes of the person who tried it
- A recording (up to three minutes) of the release with the listeners running
- internship_report (PDF or .md) and slides, updated with this project, in the same place as the rest of your work

## How to submit

Put everything in one public GitHub repository. Open the link in a private or incognito window to check that it opens without signing in. Paste the link into the Task 6 box on your Torodo dashboard. Do not upload files to Torodo. A person reviews every submission within 24 hours. If something needs fixing, you'll get specific notes and can resubmit.

## Acceptance criteria

Your reviewer will check:

1. The repository opens without a login, has no secret in the code, the image or the history, and the pipeline is green.
2. The full release from 1.8 to 2.0 ran with at least 20 requests a second, 0 failed and 0 wrong, as the output shows.
3. The plan has a way back for each step, and the old column is removed only in the last step.
4. Each pair of neighbouring versions was tested with the same database.
5. The image is smaller than 150 MB, does not run as root and can be traced to its commit.
6. In the drill, the fault in version 2.1 was found, the service went back in under two minutes and the wrong rows were repaired.
7. The post-mortem blames no person, has a time line and leads to a check that now catches the fault.
8. The internship report has a section on this project with its result and an honest account of what went wrong, and the slides cover it in a talk of five to eight minutes.

## Self-check before you submit

- What happens if the release stops halfway and everybody goes home?
- Which step can you not take back, and when is it safe?
- How did you notice the fault in version 2.1, and how long did it take?
- Would the listeners program notice every kind of mistake?
- Could your colleague release on a Friday evening with only your guide?

## Tools

Free tools only: Python 3, Docker or Podman with Compose, nginx, Caddy or Traefik, Trivy for scanning, Git and a free GitHub account with Actions and its container registry.

---

Data notice: all data is synthetic and created for Torodo. Kathavan Audio, its servers, alerts, incidents and listeners and every person, number and record in this kit are fictional. Everything runs on your own computer: never send load or alerts to a real system.
