"""
GuestSign AI - RAG test runner (Step 2)

What this program does:
1. Loads 30 hotel rules.
2. For each guest question, the retriever picks the 3 best rules.
3. Only those rules are sent to the AI (not all 30).
4. Prints which rules were picked, the AI answer, and PASS / FAIL.
5. Reports TWO scores: did retrieval find the right rule, and did the AI answer well.

Run:  python3 test_rag.py            (word search)
      python3 test_rag.py --meaning   (meaning search)
      add --judge to ALSO grade every answer with an AI judge (stricter)
"""

import os
import sys

import anthropic

from grader import judge
from questions import ALL_TESTS, EXPECTED_RULE
from retriever import Retriever, load_rules
from test_runner import MODEL, is_good


def rules_for_judge(found_rules):
    """The same rules the assistant saw, so the judge can check facts against them."""
    if not found_rules:
        return "(No rules were given to the assistant.)"
    return "\n".join(f"{r['id']}. {r['title']}: {r['text']}" for r in found_rules)


def build_system_prompt(found_rules):
    if found_rules:
        rules_text = "\n".join(f"{r['id']}. {r['title']}: {r['text']}" for r in found_rules)
    else:
        rules_text = "(No matching rules were found.)"
    return (
        "You are a hotel assistant. Answer ONLY using the rules below.\n"
        "If the answer is not in the rules, say you don't know and suggest contacting the front desk.\n"
        "Use ONLY facts written in the rules. Do not add advice, instructions, steps or details that are\n"
        "not in the rules (for example, do not tell guests to request, book, ask or arrange anything\n"
        "unless a rule says so). Keep answers short and friendly.\n\n"
        f"RULES:\n{rules_text}"
    )


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No API key found. Set ANTHROPIC_API_KEY in your terminal first.")
        sys.exit(1)

    client = anthropic.Anthropic()
    rules = load_rules("data/rules.txt")
    if "--meaning" in sys.argv:
        from retriever_embed import EmbeddingRetriever

        print("Using MEANING search (embeddings)\n")
        retriever = EmbeddingRetriever(rules)
    else:
        print("Using WORD search\n")
        retriever = Retriever(rules)

    use_judge = "--judge" in sys.argv
    judge_pass = 0
    judge_failed = []
    judge_details = []
    disagreements = []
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
        print(f"Keyword check: {'PASS' if ok else 'FAIL'}")

        if use_judge:
            j_ok, reason, j_in, j_out = judge(client, MODEL, question, answer, rules_for_judge(found))
            total_in += j_in
            total_out += j_out
            judge_pass += 1 if j_ok else 0
            if not j_ok:
                judge_failed.append(number)
                judge_details.append((number, question, answer, reason))
            if j_ok != ok:
                disagreements.append(number)
            print(f"Judge: {'PASS' if j_ok else 'FAIL'} - {reason}")
            if j_ok != ok:
                print("   ^ the keyword check and the judge DISAGREE here. Read the answer.")
        print()

    print("=" * 40)
    print(f"Retrieval: {retrieval_hits} / {retrieval_total} found the right rule")
    print(f"Retrieval misses (question numbers): {retrieval_misses if retrieval_misses else 'none'}")
    print(f"Keyword check: {answer_pass} / {len(ALL_TESTS)} passed")
    print(f"Keyword failures: {failed if failed else 'none'}")
    if use_judge:
        print(f"AI judge:      {judge_pass} / {len(ALL_TESTS)} passed")
        print(f"Judge failures: {judge_failed if judge_failed else 'none'}")
        print(f"Keyword and judge disagree on: {disagreements if disagreements else 'none'}")
    print(f"Tokens used: {total_in} in, {total_out} out")
    if use_judge and judge_details:
        print("\nJUDGE FAILURES IN DETAIL")
        print("-" * 40)
        for number, question, answer, reason in judge_details:
            short = answer if len(answer) <= 350 else answer[:350] + "..."
            print(f"Q{number}: {question}")
            print(f"  AI said: {short}")
            print(f"  Judge:   {reason}\n")
    print("Read the answers too. When a retrieval MISS happens, the AI never saw the right rule.")


if __name__ == "__main__":
    main()
