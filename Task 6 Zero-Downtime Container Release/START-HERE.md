# Start here: Task 6, Zero-Downtime Container Release

This is all you need for your certificate. `README.md` describes the full project. It is optional, for those who want to do more.

## Steps

1. **Run the service.** Start app/v1/app.py and, in a second window, tools/listeners.py. The listeners ask the service again and again and count errors.
2. **See the problem.** Stop the service and start it again. How many listeners got an error?
3. **Read the old container file.** Open Dockerfile.today. Find four things that are not good, for example "latest" or a password in the file.
4. **Write a better one.** Write your own Dockerfile: a fixed version, no password, no root user, only the files that are needed. Compare the size.
5. **Run two copies.** Start two containers behind nginx or Caddy. The listeners talk only to nginx or Caddy.
6. **Change one after the other.** Make a small change in version 1, for example a new text. Replace the first copy, wait until it answers, then replace the second. The listeners should see no error.
7. **Let GitHub build it.** Write a GitHub Actions file that tests and builds your image with each push.
8. **Explain it.** Write a guide with the steps of a release and the way back. Add the numbers of the listeners before and after.

## What you submit

- One public GitHub link with the Dockerfile, the proxy settings, the GitHub Actions file, the output of the listeners and your guide

Write this title at the top of your work: **Task 6: Zero-Downtime Container Release**

Paste one link that opens without signing in into Task 6 on your Torodo dashboard. More links go into the note for your reviewer.

## What your reviewer looks for

- The four problems of the old file are gone.
- The output shows the errors before and after.
- GitHub Actions is green.
- The guide has a way back.
