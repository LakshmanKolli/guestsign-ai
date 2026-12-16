# Lesson 4: grading the AI (Day 3)

## The idea
A score is only as good as the marker. Check how an answer was marked before trusting the number.

## What happened (word search, Dec 16)
- Keyword check: 18 / 18. AI judge v1: 9 / 18.
- 2 real failures: "play music at midnight" (Q4) and "friend visit at 11 PM" (Q17).
  The word search found no rule, so the AI had nothing to read and said "I don't know".
  The keyword check passed them anyway because the refusal contained "quiet hours".
- 7 false failures (Q1, Q3, Q9, Q11, Q12, Q13, Q14): the judge could not see the rules, so it
  called true extra facts "invented". Fixed in judge v2, which is shown the rules the AI was given.

## Where the mistakes were
| Step | Mistake | Fix |
| --- | --- | --- |
| Search | Word search found no rule | Meaning search (Day 2) |
| Marker 1 | Keyword check too easy | AI judge |
| Marker 2 | Judge v1 too strict | Judge v2 sees the rules |

## What I understood (my own answer)
The AI said "I don't know" because no words matched between the question and the rule,
so the search gave it no rules.

## Not yet verified
- python3 test_rag.py --meaning --judge (judge v2 with meaning search) has not been run.
  Expected: Q4 and Q17 should now pass. This is a prediction, not a result.
- Judge verdicts should be spot-checked by reading a few of them.
