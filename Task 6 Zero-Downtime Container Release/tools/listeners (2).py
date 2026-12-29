"""Pretend listeners: add items and read them again, all the time, and count every failure.

    python tools/listeners.py http://localhost:8080 --seconds 300 --rate 20

Old phone apps send {"title", "dur"}; new ones also send duration_s and language. Both must always work.
Uses only the standard library. Point it only at your own computer.
"""
import argparse
import json
import random
import threading
import time
import urllib.error
import urllib.request

a = argparse.ArgumentParser()
a.add_argument('url')
a.add_argument('--seconds', type=int, default=60)
a.add_argument('--rate', type=float, default=20)
a = a.parse_args()
assert a.url.split('//')[1].split(':')[0] in ('localhost', '127.0.0.1'), 'only your own computer, please'
lock, res, kept, seen = threading.Lock(), {'writes': 0, 'reads': 0, 'failed': 0, 'wrong': 0}, [], {}


def call(path, body=None):
    req = urllib.request.Request(a.url + path, json.dumps(body).encode() if body else None, {'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read())


def one(i):
    try:
        if i % 2 == 0 or not kept:
            m, s = random.randint(1, 95), random.randint(0, 59)
            body = {'title': f'Story {i}', 'dur': f'{m}:{s:02d}'}
            if i % 4 == 0:
                body |= {'duration_s': m * 60 + s, 'language': 'mr'}
            out = call('/items', body)
            with lock:
                res['writes'] += 1
                kept.append((out['id'], body))
                seen[out.get('version')] = seen.get(out.get('version'), 0) + 1
        else:
            n, body = random.choice(kept)
            out = call(f'/items/{n}')
            with lock:
                res['reads'] += 1
                if out['title'] != body['title'] or out['dur'] != body['dur']:
                    res['wrong'] += 1
                    print(time.strftime('%H:%M:%S'), 'WRONG', body, out)
    except (OSError, ValueError, KeyError, urllib.error.URLError) as e:
        with lock:
            res['failed'] += 1
            print(time.strftime('%H:%M:%S'), 'FAILED', type(e).__name__, e)


start, i, threads = time.time(), 0, []
while time.time() - start < a.seconds:
    t = threading.Thread(target=one, args=(i,))
    t.start()
    threads.append(t)
    i += 1
    time.sleep(max(0, start + i / a.rate - time.time()))
for t in threads:
    t.join()
print(json.dumps({**res, 'answered_by': seen}))
