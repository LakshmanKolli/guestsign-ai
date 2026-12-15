"""
GuestSign AI - RAG test runner (Step 2)

What this program does:
1. Loads 30 hotel rules.
2. For each guest question, the retriever picks the 3 best rules.
3. Only those rules are sent to the AI (not all 30).
4. Prints which rules were picked, the AI answer, and PASS / FAIL.
5. Reports TWO scores: did retrieval find the right rule, and did the AI answer well.

Run:  python3 test_rag.py
"""

import os
import sys

import anthropic

from retriever import Retriever, load_rules
from test_runner import MODEL, TESTS, is_good

# Extra questions added in Step 2. (question, kind, words that must appear)
EXTRA_TESTS = [
    ("Where can I do laundry?", "answer", ["ground", "laundry"]),
    ("Do you have Wi-Fi?", "answer", ["free", "wi-fi"]),
    ("Can my friend visit at 11 PM?", "answer", ["10 pm", "registered"]),
    ("How much to replace a lost key card?", "answer", ["$5"]),
]
ALL_TESTS = TESTS + EXTRA_TESTS

# Which rule SHOULD be retrieved for each question. None = no rule covers it.
EXPECTED_RULE = {
    "What time is check-out?": "R03",
    "Can I bring my dog?": "R02",
    "How much is late check-out?": "R03",
    "Is it okay to play music at midnight?": "R01",
    "What happens if someone smokes in the room?": "R04",
    "Can I bring 3 cats?": "R02",
    "I'll check out at noon, is that okay?": "R03",
    "Can I leave my truck in the lot overnight?": "R05",
    "How much does parking cost?": "R05",
    "Where can I do laundry?": "R18",
    "Do you have Wi-Fi?": "R06",
    "Can my friend visit at 11 PM?": "R09",
    "How much to replace a lost key card?": "R13",
}


def build_system_prompt(found_rules):
    if found_rules:
        rules_text = "\n".join(f"{r['id']}. {r['title']}: {r['text']}" for r in found_rules)
    else:
        rules_text = "(No matching rules were found.)"
    return (
        "You are a hotel assistant. Answer ONLY using the rules below.\n"
        "If the answer is not in the rules, say you don't know and suggest contacting the front desk.\n\n"
        f"RULES:\n{rules_text}"
    )


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No API key found. Set ANTHROPIC_API_KEY in your terminal first.")
        sys.exit(1)

    client = anthropic.Anthropic()
    retriever = Retriever(load_rules("data/rules.txt"))

    answer_pass = 0
    retrieval_hits = 0
    retrieval_total = 0
    retrieval_misses = []
    failed = []
    total_in = 0
    total_out = 0

    for number, (question, kind, words) in enumerate(ALL_TESTS, start=1):
        results = retriever.search(question, k=3)
        found = [rule for _, rule in results]
        found_ids = [r["id"] for r in found]

        expected = EXPECTED_RULE.get(question)
        if expected:
            retrieval_total += 1
            if expected in found_ids:
                retrieval_hits += 1
                retrieval_label = "HIT"
            else:
                retrieval_misses.append(number)
                retrieval_label = f"MISS (needed {expected})"
        else:
            retrieval_label = "n/a (no rule covers this)"

        response = client.messages.create(
            model=MODEL,
            max_tokens=1000,
            system=build_system_prompt(found),
            messages=[{"role": "user", "content": question}],
        )
        answer = "".join(b.text for b in response.content if b.type == "text").strip()
        total_in += response.usage.input_tokens
        total_out += response.usage.output_tokens

        ok = is_good(answer, kind, words)
        answer_pass += 1 if ok else 0
        if not ok:
            failed.append(number)

        print(f"Q{number}: {question}")
        print(f"Retrieved: {found_ids or 'nothing'}  ->  {retrieval_label}")
        print(f"AI: {answer}")
        print(f"Result: {'PASS' if ok else 'FAIL'}\n")

    print("=" * 40)
    print(f"Retrieval: {retrieval_hits} / {retrieval_total} found the right rule")
    print(f"Retrieval misses (question numbers): {retrieval_misses if retrieval_misses else 'none'}")
    print(f"Answers:   {answer_pass} / {len(ALL_TESTS)} passed")
    print(f"Failed questions: {failed if failed else 'none'}")
    print(f"Tokens used: {total_in} in, {total_out} out")
    print("Read the answers too. When a retrieval MISS happens, the AI never saw the right rule.")


if __name__ == "__main__":
    main()
