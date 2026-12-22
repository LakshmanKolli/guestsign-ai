# Lesson 10: going live

**Goal:** put the assistant on the internet with a public link.

**Live link:** https://guestsign-ai.onrender.com/

## What I did
1. Added deployment files: `requirements.txt` (shopping list), `render.yaml` (recipe for the host), a `/health` page.
2. Created the site on Render from the repo (Blueprint). Typed the secrets (`ANTHROPIC_API_KEY`, `STAFF_PASSWORD`) into Render's own secret boxes, never into the code or chat.
3. Debugged why it hung.

## What went wrong, and how it was found
- The free server (512 MB memory, 0.1 CPU) could not load the meaning-search model, so questions hung.
- Fix 1: a setting `RETRIEVER=word` switches to the light word search.
- A check-up page `/status` showed the setting had not been saved (it said "not set"). A page that shows settings as yes/no, never secrets, saved a lot of guessing.
- A second page `/selftest` made one tiny real AI call and showed the exact error: a Python import crash ("partially initialized module").
- Real cause: two threads (background warm-up and a request) created the AI connection at the same moment. Fix: create it once, in the main thread, behind a lock, and reuse it.
- Lesson: when something just says "thinking", add messages and check-up pages so the app can tell you what is wrong.

## Free hosting trade-offs (know these for interviews)
- Sleeps after 15 minutes idle, about 1 minute to wake.
- Files such as the question log are lost on restart.
- Meaning search needs more memory than the free plan: either pay (about $7/month) or use word search.

## Result
Guest asked "Is breakfast available?" and got a refusal passed to the front desk (correct, not in the rules). Guest asked "What time is check-out?" and got 11 AM plus late check-out $15 until 1 PM (correct).
