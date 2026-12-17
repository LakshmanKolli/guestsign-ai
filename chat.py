"""
GuestSign AI - chat with the assistant (Step 5)

You play the guest. Type a question, read the answer. Type  quit  to stop.
Every question is saved to data/question_log.csv for the staff report.

Run:  python3 chat.py
"""

import os
import sys

import anthropic

from assistant import Assistant
from retriever_embed import EmbeddingRetriever
from retriever import load_rules


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No API key found. Set ANTHROPIC_API_KEY in your terminal first.")
        sys.exit(1)

    print("Loading... (first start takes a few seconds)")
    assistant = Assistant(anthropic.Anthropic(), EmbeddingRetriever(load_rules("data/rules.txt")))

    print("\nHotel assistant ready. You are the guest. Type 'quit' to stop.\n")
    while True:
        question = input("Guest: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue
        answer, was_answered = assistant.ask(question)
        print(f"\nAssistant: {answer}")
        if not was_answered:
            print("  (saved for staff: the rules don't answer this)")
        print()

    print("Bye. Now run:  python3 report.py")


if __name__ == "__main__":
    main()
