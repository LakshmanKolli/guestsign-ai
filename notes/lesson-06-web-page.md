# Lesson 6: the assistant on a web page (Day 5)

## The idea
Guests do not use terminals. The assistant now sits behind a small web server (Flask):
  /        guest chat page
  /staff   owner report page
The browser page never holds the API key. Only the server talks to the AI, so the key stays private.

## What I ran (real AI, Dec 18)
- Guest page: dog question answered from the rules, breakfast question passed to the front desk.
- Staff page: 5 questions logged, 2 answered, 3 not answered (breakfast twice, pool once), top topic Pets.
- The log keeps questions from earlier sessions (yesterday's terminal chat), which is why the count is 5.

## Safety choices in app.py
- Page shows answers with textContent, not innerHTML, so injected HTML cannot run.
- Questions are limited to 300 characters; empty questions are rejected.
- Errors show a friendly message and print the real error in the terminal.
- Server listens on 127.0.0.1 only, so only my own computer can open it.

## Before this goes public (Day 6 and later)
- The /staff page has no password. It must be protected before deployment.
- Anyone could spam the assistant and spend my API credit. Add a rate limit and a spending cap.
- Move the API key to the host's secret settings, never into the code.

## Known issue to fix
The AI adds small details that are not in the rules (for example "ask when booking to be assigned
a pet room"). Seen on Dec 17 and Dec 18. Fix: tighten the instructions, then re-test with the judge.
