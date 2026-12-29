# Start here: Task 3, Server Configuration as Code

This is all you need for your certificate. `README.md` describes the full project. It is optional, for those who want to do more.

## Steps

1. **Read the rules.** BASELINE.md says how each server must be set up. Read section 1 and make a list of ten things you can check.
2. **Meet three servers.** The folder snapshots has text files from each server. Use api-01, api-02 and web-01. Look at packages.txt, services.txt and sshd_config.
3. **Compare with a script.** Write a small script in Bash or Python that checks the ten things for the three servers and prints OK or DIFFERENT.
4. **Look for the reason.** Is a difference allowed? Look in OPS-NOTES.md. Mark each difference: allowed, or must be repaired.
5. **Write the repair.** For two differences, write the commands or a small Ansible playbook that would repair them. Do not run it on a real server.
6. **Explain it.** In 6 to 8 sentences: which difference is the most dangerous, and why is a script better than checking by hand?

## What you submit

- One public GitHub link with your script, its result, the list of differences and the repair

Write this title at the top of your work: **Task 3: Server Configuration as Code**

Paste one link that opens without signing in into Task 3 on your Torodo dashboard. More links go into the note for your reviewer.

## What your reviewer looks for

- The script checks ten things on three servers.
- Each difference is marked as allowed or to be repaired, with a reason.
- The repair fits the difference.
