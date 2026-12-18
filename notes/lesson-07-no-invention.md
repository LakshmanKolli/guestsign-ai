# Lesson 7: stop the AI inventing details (Day 6)

## Problem
The AI added sentences that are not in the rules (for example "ask when booking to be assigned a pet room").

## Fix
Added to the instructions: use only facts written in the rules; do not add advice, steps or details;
keep answers short.

## Result (test_rag.py --meaning --judge, Dec 18)
- Retrieval: 13 / 13
- Keyword check: 18 / 18
- AI judge (v2): 18 / 18
- Keyword and judge disagree on: none
- Tokens: 13637 in, 2437 out (this includes the judge's own calls, so it is not comparable with earlier runs)

## What this does and does not prove
- Three things changed since the 9 / 18 judge run: meaning search, judge v2, and the new instruction.
  I cannot say which one fixed how much, because I changed them together.
- The judge is the same small model that writes the answers, so it may be too kind. I should read some
  of its verdicts myself.
- 18 questions is a small test. Day 7 adds trick questions (security).
