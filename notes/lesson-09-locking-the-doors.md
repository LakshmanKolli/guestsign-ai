# Lesson 9: protecting the app around the AI (Day 8)

## What I added
- /staff needs a password (username staff, password from the STAFF_PASSWORD setting).
  If no password is set, the page is turned off.
- Per-person limit: 8 questions per minute. Daily limit for everyone: 200 questions.
- Safety headers on every page.
- The assistant is built on first use, so the app can run under a web host later.

## What I checked by hand (Dec 18)
- Wrong password on /staff: refused. Right password: opened the report.
- Sent questions quickly: the 9th got "You are asking very quickly. Please wait 42 seconds."

## Limits of this protection
- The limits live in memory and reset when the server restarts.
- A person using many different addresses could get around the per-person limit.
  The daily cap and a monthly spending limit in the Anthropic Console are the real safety net.
- The staff password is one shared password. Real products use separate logins.

## Next
Put the app online with a public link, with the key and password stored in the host's secret settings.

## Spending safety (checked Dec 18)
- Anthropic API usage is paid with prepaid credits, so the most my key can spend is the balance I have loaded.
- Auto-reload is OFF in my Console (Settings > Billing), so there is no automatic top-up.
- Rule: load only a few dollars at a time until the public demo has run safely for a while.
