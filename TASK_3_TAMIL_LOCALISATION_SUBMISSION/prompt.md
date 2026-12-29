# Task 3: AI-Assisted SMS Localisation

## Model and run details
- Model: ChatGPT GPT-6
- Interface: ChatGPT web interface
- Date: 29 December 2026
- Target language: Tamil (தமிழ்)
- Audience: Jalrekha River Ferries passengers

## Full prompt used

You are a professional Tamil localisation assistant for Jalrekha River Ferries, a fictional passenger ferry service. Translate the 15 supplied English SMS templates into natural, simple, polite Tamil for daily commuters, students, traders and older passengers.

Follow the supplied Jalrekha style guide and glossary. Every message must start with `Jalrekha:` exactly. Preserve every placeholder such as `{time}`, `{ghat}`, `{route_code}`, `{minutes}`, `{vessel}`, `{new_time}`, `{hold_code}`, `{pass_id}`, `{date}`, `{amount}` and `{count}` character-for-character, including braces and spelling. Never translate placeholder names. Preserve all numbers and times, use English digits 0–9 and 24-hour times. Use `₹` directly before monetary amounts. Do not add facts or change dates, times, route status, reasons or instructions. A delay must never become a cancellation; a cancellation must never become a delay. Use short, clear, respectful, passenger-friendly Tamil. Avoid heavy formal wording, idioms, jokes and exclamation marks. Do not use emoji. Keep the essential information: what changed, where, when and what the passenger must do. Use the glossary consistently; flag conflicts rather than silently guessing. Return exactly one row for each supplied template ID, in the original order, as a table with columns `template_id` and `mt_raw`. Do not omit or invent IDs. Do not add commentary inside the table.

## Glossary supplied
- Jalrekha → keep Latin
- ferry → படகு
- jetty → படகுத்துறை
- ghat → படித்துறை
- ticket counter → டிக்கெட் கவுண்டர்
- monthly pass → மாதாந்திர பயண அட்டை
- hold (seat reservation) → இருக்கைப் பதிவு
- fog → மூடுபனி
- two-wheeler → இருசக்கர வாகனம்
- bicycle → மிதிவண்டி
- crew → படகுப் பணியாளர்கள்
- railing → தடுப்புக் கம்பி
- student concession → மாணவர் கட்டணச் சலுகை
- cancelled → ரத்து
- delayed → தாமதம்
- timetable → நேர அட்டவணை
- UPI → keep Latin

## Source input
The 15 rows in `selected_source_15.csv` are the source batch. Output only the Tamil first draft in `mt_raw`; do not post-edit it.
