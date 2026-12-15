# Lesson 2: retrieval

## The idea
With 30 rules, sending everything on every question wastes tokens and can distract the model.
A retriever picks the few rules likely to contain the answer, and only those go to the AI.

## What I built
- `retriever.py`: word matching with crude stemming and IDF weights (rare words count more)
- `test_rag.py`: runs 18 questions and reports two scores, retrieval and answers

## What to look for when you run it
- Retrieval HIT: the right rule was among the top 3
- Retrieval MISS: the AI never saw the right rule, so it cannot answer well
- Questions with no covering rule (pool, breakfast, refund, balcony) should still get "I don't know"

## Expected weakness (fixed in Step 3)
Word matching misses meaning:
- "play music at midnight" shares no word with "Quiet hours"
- "friend visit at 11 PM" shares no word with "Visitors must leave by 10 PM"

## My results
- Retrieval: 11 / 13 (misses: Q4 music at midnight, Q17 friend visit at 11 PM)
- Answers: 18 / 18 passed (but see the open question below)
- Tokens: 2961 in, 1385 out for 18 questions = about 165 in per question. Step 1 used 4061 in for 14 questions = about 290 per question, so roughly 43% less per question even though there are now 30 rules
- Open question: Q4 retrieved no rules but still passed. Why? (Read the Q4 answer. Did the AI guess from general knowledge, or did my keyword grader accept a weak answer?)
