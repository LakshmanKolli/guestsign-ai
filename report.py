"""
GuestSign AI - the staff report (Step 5)

Reads the question log and shows the hotel owner:
1. How many questions the AI could answer.
2. Which questions it could NOT answer (these are missing rules to write).
3. Which rules guests ask about most.

Run:  python3 report.py
"""

import csv
import os
from collections import Counter

from assistant import LOG_PATH
from retriever import load_rules


def main():
    if not os.path.exists(LOG_PATH):
        print("No log yet. Run  python3 chat.py  and ask a few questions first.")
        return

    with open(LOG_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("The log is empty. Ask some questions with  python3 chat.py")
        return

    titles = {r["id"]: r["title"] for r in load_rules("data/rules.txt")}
    answered = [r for r in rows if r["status"] == "answered"]
    unanswered = [r for r in rows if r["status"] == "unanswered"]

    print("=" * 44)
    print("GUEST QUESTIONS REPORT")
    print("=" * 44)
    print(f"Total questions:  {len(rows)}")
    print(f"Answered:         {len(answered)}  ({round(100 * len(answered) / len(rows))}%)")
    print(f"Not answered:     {len(unanswered)}")

    print("\nQUESTIONS THE RULES DO NOT ANSWER (write a rule for these):")
    if unanswered:
        for question, count in Counter(r["question"] for r in unanswered).most_common():
            print(f"  - {question}" + (f"  (asked {count} times)" if count > 1 else ""))
    else:
        print("  none")

    # For answered questions, the first rule found is the best match.
    topics = Counter(r["rules_found"].split()[0] for r in answered if r["rules_found"])
    print("\nTOPICS GUESTS ASK ABOUT MOST:")
    for rule_id, count in topics.most_common(3):
        print(f"  {titles.get(rule_id, rule_id)}: {count}")
    print()


if __name__ == "__main__":
    main()
