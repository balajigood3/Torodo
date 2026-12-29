# The release that nobody notices

Kathavan moves its playlist service into containers, and at the same time from version 1.8 to 2.0. Last time, the app was away for four minutes at 21:10, and 1,900 listeners lost what they were saving.

1. From the first to the last minute, `listeners.py` at 20 requests a second shows **0 failed and 0 wrong**.
2. Version 1.8 and version 2.0 run side by side for some minutes. Both must work with the same database during that time.
3. Old phone apps send `dur` ("12:30") and read `dur`. They will be in use for a year.
4. At each step there is a way back that loses no data. The last step, which removes the old column, may only happen when nobody needs the way back any more.
5. A server that is not ready gets no listeners. A server that is stopping finishes its work first.
6. The container runs without root rights, has a fixed base version, has no secret inside and is smaller than 150 MB.
7. The pipeline builds once. The same image is tested and then released. Each image can be traced to its commit.
8. A release is one command or one button. A way back is also one command, and takes less than two minutes.
9. SQLite on one shared volume is fine for this exercise. Write down what would change with a real database server.
