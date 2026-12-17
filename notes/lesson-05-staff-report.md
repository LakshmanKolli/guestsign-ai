# Lesson 5: the staff report (Day 4)

## The idea
A hotel owner does not pay for a chatbot. The owner pays to learn what guests ask and what the
rules do not answer yet. Every question is logged (question, rules found, answered or not),
and report.py turns the log into a short report.

## What I ran (real AI, Dec 17)
Questions typed in chat.py: swimming pool, dog, breakfast.
Report: 3 questions, 1 answered, 2 not answered (pool, breakfast), top topic: Pets.

## What it means
- The two unanswered questions are missing rules. Adding one line to data/rules.txt teaches the AI.
- The 33% answered figure is not meaningful: I asked the unknown questions on purpose.
  With real guests the number would show how complete the rules are.

## Things to watch
- The dog answer added "request a pet room when you book", which is not in the rules.
  The strict marker from Day 3 is designed to catch this kind of invention.
- The question log must never be committed (it is in .gitignore) because it may hold real guest data.

## Files
assistant.py (answer and log), chat.py (play the guest), report.py (owner report)
