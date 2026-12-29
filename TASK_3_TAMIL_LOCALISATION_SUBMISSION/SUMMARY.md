# Task 3: AI-Assisted SMS Localisation

**Language:** Tamil (ta)  
**Model:** ChatGPT GPT-6, ChatGPT web interface  
**Date:** 29 December 2026  
**Scope:** 15 selected messages from the supplied starter kit.

The first drafts most often needed terminology and fluency edits, especially for ferry operations, seat holds and passenger instructions. The most serious risk was confusing a delay with a cancellation, because that could cause a passenger to miss a service; the delay and cancellation wording was therefore checked explicitly. Some drafts used a literal or awkward term where a short passenger-facing Tamil expression was clearer. Money formatting was also localised to the rupee symbol required by the style guide. I would strengthen the prompt by adding approved Tamil example sentences for each operational status and by requiring a separate status label check before returning each translation. I would also ask the model to report every placeholder and numeric value copied from the source so that these can be compared automatically. The proposed final translations and mistake labels are editorial drafts and must be read aloud and approved by the submitter before being represented as their own human post-edit.

## Review status and limitations

- 15 selected messages have a Tamil first-draft column and a proposed corrected column.
- Placeholder strings are retained in both columns.
- The review sheet records one worst-error category and severity per draft.
- Back-translation and five-person reader testing have **not** been performed; those fields are intentionally marked pending rather than fabricated.
- This package covers the 15-message short task, not the optional 41-template full version.
- The QA note reports local checks on these 15 rows only; it is not the original `tools/check_sms.py` report for all 41 source templates.
