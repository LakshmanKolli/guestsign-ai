"""
GuestSign AI - word search vs meaning search (Step 3)

Runs BOTH searches on the same questions and shows which one finds the right rule.
It does NOT call the Anthropic API, so it costs nothing and needs no key.

Run:  python3 compare_retrievers.py
"""

from questions import EXPECTED_RULE, MEANING_QUESTIONS
from retriever import Retriever, load_rules
from retriever_embed import EmbeddingRetriever


def ids(results):
    return [rule["id"] for _, rule in results]


def run_section(title, pairs, word, meaning):
    print(f"\n{title}")
    print("-" * len(title))
    word_hits = 0
    meaning_hits = 0
    for question, expected in pairs:
        w = ids(word.search(question, k=3))
        m = ids(meaning.search(question, k=3))
        w_ok = expected in w
        m_ok = expected in m
        word_hits += w_ok
        meaning_hits += m_ok
        print(f"{question}")
        print(f"   needs {expected} | words: {'HIT ' if w_ok else 'MISS'} {w or 'nothing'}"
              f" | meaning: {'HIT ' if m_ok else 'MISS'} {m}")
    print(f"=> Word search:    {word_hits} / {len(pairs)}")
    print(f"=> Meaning search: {meaning_hits} / {len(pairs)}")
    return word_hits, meaning_hits, len(pairs)


def main():
    rules = load_rules("data/rules.txt")
    word = Retriever(rules)
    print("Loading the meaning model (first run downloads about 100 MB)...")
    meaning = EmbeddingRetriever(rules)

    a = run_section("Part 1: the 13 questions from Step 2", list(EXPECTED_RULE.items()), word, meaning)
    b = run_section("Part 2: guests who use different words", MEANING_QUESTIONS, word, meaning)

    print("\n" + "=" * 40)
    print(f"Word search:    {a[0] + b[0]} / {a[2] + b[2]}")
    print(f"Meaning search: {a[1] + b[1]} / {a[2] + b[2]}")
    print("Look at every MISS. Ask: why did that search not find the rule?")


if __name__ == "__main__":
    main()
