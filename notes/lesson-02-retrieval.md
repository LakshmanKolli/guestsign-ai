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
- Retrieval: ___ / 13
- Answers: ___ / 18
- Tokens: ___ in, ___ out (Step 1 sent all 5 rules each time)
- Which misses surprised me, and why: ___
