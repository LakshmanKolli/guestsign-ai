# Lesson 3: meaning search (embeddings)

## The idea
Word search matches the same words. Meaning search turns text into numbers (an embedding)
and finds the rules whose numbers are closest to the question's. Model: BAAI/bge-small-en-v1.5,
runs locally and free (about 67 MB).

## Results (compare_retrievers.py, Dec 16)

| Test set | Word search | Meaning search |
| --- | --- | --- |
| 13 questions from Step 2 | 11 / 13 | 13 / 13 |
| 6 questions with different wording | 2 / 6 | 6 / 6 |
| Total | 13 / 19 | 19 / 19 |

Fixed by meaning search: "play music at midnight" (needed Quiet hours), "friend visit at 11 PM",
"puppy", "loud at night", "bike in my room", "who can come see me late in the evening".

## Full test with the AI (test_rag.py --meaning, Dec 16)
- Retrieval: 13 / 13 (word search: 11 / 13)
- Answers: 18 / 18 (word search: 18 / 18, so the answer score did not change)
- Tokens: 3480 in, 1392 out (word search: 2961 in). Meaning search always sends 3 rules, so it costs a bit more per question.
- Lesson: the answer score was 18/18 both times, so my keyword grader cannot tell the two systems apart. A better grader is the next step.

## What I still must check
- A HIT means the right rule was in the top 3, not that it was first
  (for "Are animals allowed?" the right rule was second).
- Meaning search always returns 3 rules, even for questions no rule covers (pool, breakfast).
  The AI must still say "I don't know". Test with: python3 test_rag.py --meaning
- 19 questions is a small test. More questions will find more weaknesses.

## My explanation in my own words
"Play music at midnight" failed before because the old search matched exact words, and the question shares no words with the Quiet hours rule, so it found nothing. The new search turns both the question and each rule into numbers that capture meaning, and picks the rules whose numbers are closest, so it finds Quiet hours even though the words differ.
