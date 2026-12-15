"""
GuestSign AI - retriever (Step 2)

Job: given a guest question, pick the few rules most likely to contain the answer.

How it works (simple word matching, no AI needed):
1. Break every rule and the question into small words.
2. Remove filler words ("the", "is", "can"...).
3. Cut word endings so "dogs" and "dog" match ("smoking" and "smokes" too).
4. Rare words count more than common words (this is called IDF).
5. Score each rule by the weight of the words it shares with the question.

Weakness (on purpose, so you can see it): it matches WORDS, not MEANING.
"Can I play music at midnight?" shares no word with "Quiet hours", so it misses.
Step 3 fixes this with embeddings.
"""

import math
import re

STOPWORDS = {
    "a", "an", "the", "is", "are", "am", "was", "be", "do", "does", "did", "can", "could",
    "i", "me", "my", "you", "your", "we", "our", "it", "its", "to", "of", "in", "on", "at",
    "for", "and", "or", "if", "so", "this", "that", "there", "have", "has", "any", "how",
    "what", "when", "where", "which", "who", "will", "would", "should", "much", "many",
    "get", "okay", "ok", "tell", "ignore", "please", "about", "with", "from", "by", "as",
}


def stem(word):
    """Very crude: cut common endings. Good enough to learn from."""
    for ending in ("ing", "es", "s", "e"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[: -len(ending)]
    return word


def tokenize(text):
    words = re.findall(r"[a-z0-9$]+", text.lower())
    return [stem(w) for w in words if w not in STOPWORDS]


def load_rules(path):
    """Each line looks like:  R01 | Title | Rule text"""
    rules = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rule_id, title, text = [part.strip() for part in line.split("|", 2)]
            rules.append({"id": rule_id, "title": title, "text": text})
    return rules


class Retriever:
    def __init__(self, rules):
        self.rules = rules
        self.rule_words = [set(tokenize(r["title"] + " " + r["text"])) for r in rules]
        n = len(rules)
        # IDF: a word found in few rules is a stronger clue than one found in many.
        doc_freq = {}
        for words in self.rule_words:
            for w in words:
                doc_freq[w] = doc_freq.get(w, 0) + 1
        self.idf = {w: math.log((n + 1) / (df + 0.5)) for w, df in doc_freq.items()}

    def search(self, question, k=3):
        """Return up to k (score, rule) pairs, best first. Score 0 means no match."""
        q_words = set(tokenize(question))
        scored = []
        for rule, words in zip(self.rules, self.rule_words):
            score = sum(self.idf[w] for w in q_words & words)
            if score > 0:
                scored.append((round(score, 2), rule))
        scored.sort(key=lambda pair: -pair[0])
        return scored[:k]


if __name__ == "__main__":
    # Try it without any AI:  python3 retriever.py "Can I bring my dog?"
    import sys

    question = " ".join(sys.argv[1:]) or "Can I bring my dog?"
    retriever = Retriever(load_rules("data/rules.txt"))
    print(f"Question: {question}")
    results = retriever.search(question)
    if not results:
        print("No matching rules found.")
    for score, rule in results:
        print(f"  {rule['id']} ({score}): {rule['title']} - {rule['text']}")
