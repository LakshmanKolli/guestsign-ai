"""
GuestSign AI - the staff report (Step 5)

Reads the question log and gives the hotel owner:
1. How many questions the AI could answer.
2. Which questions it could NOT answer (these are missing rules to write).
3. Which rules guests ask about most.

Run:  python3 report.py
(The web page in app.py shows the same report at /staff.)
"""

import csv
import os
from collections import Counter

from assistant import LOG_PATH
from retriever import load_rules


def build_report(log_path=LOG_PATH, rules_path="data/rules.txt"):
    """Read the log and return the report as a dictionary, or None if there are no questions yet."""
    if not os.path.exists(log_path):
        return None
    with open(log_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return None

    titles = {r["id"]: r["title"] for r in load_rules(rules_path)}
    answered = [r for r in rows if r["status"] == "answered"]
    unanswered = [r for r in rows if r["status"] == "unanswered"]

    # For answered questions, the first rule found is the best match.
    topics = Counter(r["rules_found"].split()[0] for r in answered if r["rules_found"])
    return {
        "total": len(rows),
        "answered": len(answered),
        "unanswered": len(unanswered),
        "percent_answered": round(100 * len(answered) / len(rows)),
        "unanswered_questions": Counter(r["question"] for r in unanswered).most_common(),
        "top_topics": [(titles.get(rule_id, rule_id), count) for rule_id, count in topics.most_common(3)],
    }


def main():
    report = build_report()
    if report is None:
        print("No questions logged yet. Run  python3 chat.py  or  python3 app.py  and ask a few questions first.")
        return

    print("=" * 44)
    print("GUEST QUESTIONS REPORT")
    print("=" * 44)
    print(f"Total questions:  {report['total']}")
    print(f"Answered:         {report['answered']}  ({report['percent_answered']}%)")
    print(f"Not answered:     {report['unanswered']}")

    print("\nQUESTIONS THE RULES DO NOT ANSWER (write a rule for these):")
    if report["unanswered_questions"]:
        for question, count in report["unanswered_questions"]:
            print(f"  - {question}" + (f"  (asked {count} times)" if count > 1 else ""))
    else:
        print("  none")

    print("\nTOPICS GUESTS ASK ABOUT MOST:")
    for title, count in report["top_topics"]:
        print(f"  {title}: {count}")
    print()


if __name__ == "__main__":
    main()
