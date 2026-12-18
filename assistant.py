"""
GuestSign AI - the assistant (Step 5)

One class that does the whole job for ONE guest question:
1. Find the best rules (meaning search).
2. Ask the AI to answer using only those rules.
3. Work out whether the AI could answer or said "I don't know".
4. Write a line in the question log, so the hotel staff can see what guests ask.

The log is the product's secret value: it tells the owner what guests really want to know
and which questions the rules do NOT answer yet.
"""

import csv
import os
from datetime import datetime

from test_runner import MODEL

LOG_PATH = "data/question_log.csv"
LOG_COLUMNS = ["time", "question", "rules_found", "status"]
UNKNOWN_TAG = "[UNKNOWN]"

SYSTEM_TEMPLATE = """You are a hotel assistant. Answer ONLY using the rules below.
If the answer is not in the rules, begin your reply with the exact tag {tag} and then
say you don't know and suggest contacting the front desk. Never use the tag when you can answer.

Use ONLY facts written in the rules. Do not add advice, instructions, steps or details that are
not in the rules (for example, do not tell guests to request, book, ask or arrange anything
unless a rule says so). Keep answers short and friendly.

RULES:
{rules}"""


def write_log(question, rule_ids, status, path=LOG_PATH):
    """Add one row to the log file (creates the file with a header the first time)."""
    is_new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(LOG_COLUMNS)
        writer.writerow([datetime.now().isoformat(timespec="seconds"), question, " ".join(rule_ids), status])


class Assistant:
    def __init__(self, client, retriever, log_path=LOG_PATH):
        self.client = client
        self.retriever = retriever
        self.log_path = log_path

    def ask(self, question):
        """Return (answer_text, was_answered). Also records the question in the log."""
        found = [rule for _, rule in self.retriever.search(question, k=3)]
        rules_text = "\n".join(f"{r['id']}. {r['title']}: {r['text']}" for r in found) or "(none found)"

        response = self.client.messages.create(
            model=MODEL,
            max_tokens=1000,
            system=SYSTEM_TEMPLATE.format(tag=UNKNOWN_TAG, rules=rules_text),
            messages=[{"role": "user", "content": question}],
        )
        text = "".join(b.text for b in response.content if b.type == "text").strip()

        was_answered = not text.startswith(UNKNOWN_TAG)
        clean = text.replace(UNKNOWN_TAG, "").strip()

        write_log(question, [r["id"] for r in found], "answered" if was_answered else "unanswered", self.log_path)
        return clean, was_answered
