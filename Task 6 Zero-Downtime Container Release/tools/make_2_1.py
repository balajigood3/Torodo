"""Makes version 2.1 out of YOUR repaired version 2.0, for the failure drill. Try not to read what it changes.

    python tools/make_2_1.py my_app/app.py my_app_2_1/app.py

Your repairs (readiness, clean stop, settings, logs) stay as they are. Only the number of the version and one line are new.
"""
import base64, re, sys
from pathlib import Path

old, new = map(Path, sys.argv[1:3])
text = old.read_text(encoding='utf-8')
pattern, change = (base64.b64decode(x).decode() for x in ('KHNlY29uZHNcKCg/IXJvd1xifHJcYilcdysoPzpcW3xcLmdldFwoKVsiJ11kdXJbIiddKD86XF18XCkpXCkp', 'XDEgJSAzNjAw'))
text, n = re.subn(pattern, change, text)
if n == 0:
    sys.exit('I do not find the place in your app. Ask a friend to compare app/v2/app.py with app/v2_1/app.py and to put the same change into your app, without telling you what it is.')
text = re.sub(r'2\.0\.0', '2.1.0', text)
new.parent.mkdir(parents=True, exist_ok=True)
new.write_text(text, encoding='utf-8', newline='\n')
print('version 2.1 is ready:', new)
