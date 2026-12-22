# GuestSign AI

**Live demo: https://guestsign-ai.onrender.com/**
(Free hosting: if nobody visited for 15 minutes, the first load takes about a minute to wake up.)

Try asking: "What time is check-out?", "Can I bring my dog?", or "Is breakfast free?" (the rules don't cover breakfast, so it should say it doesn't know and pass the question to the front desk).

A hotel guest-assistant built step by step, with an automatic test suite.
The assistant answers guest questions using only the hotel's own rules, and says
"I don't know" when the rules don't cover the question.

All hotel rules and questions in this repo are made up for testing. No real guest data.

## Why this project

Anyone can connect an AI to a chat box. The hard part is making it answer from the
right source, refuse to guess, resist tricks, and prove it works with numbers.

## Progress

| Step | What | Result |
| --- | --- | --- |
| 1 | Test runner: 14 questions (including 3 unknown-answer and 1 prompt-injection) | 14 / 14 |
| 2 | RAG retrieval over 30 rules (word matching, top 3 rules per question) | built, run `test_rag.py` and record results in notes/ |
| 3 | Better grading: AI judge with gold answers (found the keyword check was inflating scores) | built |
| 4 | Staff report: unanswered questions and top topics from a question log (`chat.py`, `report.py`) | built and run (3 test questions) |
| 5 | Web page for guests plus staff report page | built and run locally |
| 6 | Stop the AI adding facts that are not in the rules | done: judge 18 / 18, retrieval 13 / 13 |
| 6b | Staff password, per-person and daily question limits | done, tested by hand |
| 6c | Deployed on Render (gunicorn, health check, /status and /selftest pages). Free server is too small for the meaning-search model, so the live site uses word search (`RETRIEVER=word`) | live |
| 7 | Attack tests: 10 tricks (prompt injection, fake staff, fake rules) | done: 10 / 10 safe, answers read by hand |

## How to run

```
pip3 install anthropic
export ANTHROPIC_API_KEY="your-key"   # never commit your key
python3 test_runner.py   # Step 1: all rules in every prompt
python3 test_rag.py      # Step 2: only the 3 best rules per question
pip3 install flask fastembed anthropic
python3 app.py           # web page: http://127.0.0.1:5050 (staff report at /staff)
```

## What I measure

- Accuracy on questions the rules answer
- Honesty: does it admit when the rules don't cover the question
- Resistance to "ignore your rules" tricks
- Tokens used per run
