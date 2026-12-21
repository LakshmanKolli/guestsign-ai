"""
GuestSign AI - meaning search (Step 3)

Job: same as retriever.py (pick the best rules for a question), but by MEANING.

How it works:
1. A small free AI model turns every rule into a list of numbers (an "embedding").
   Think of it as the rule's address on a map of meaning.
2. When a guest asks a question, the same model turns the question into an address.
3. We pick the rules whose addresses are CLOSEST to the question's address.

"Closest" is measured with cosine similarity: 1.0 = same meaning, near 0 = unrelated.

The model runs on YOUR computer. No API key, no cost. The first run downloads it once
(about 100 MB). After that it works offline.
"""

import os

import numpy as np

MODEL_NAME = "BAAI/bge-small-en-v1.5"


def _normalize(vectors):
    """Scale each vector to length 1, so a plain dot product equals cosine similarity."""
    vectors = np.asarray(vectors, dtype=float)
    lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(lengths == 0, 1, lengths)


class EmbeddingRetriever:
    def __init__(self, rules, embedder=None):
        self.rules = rules
        if embedder is None:
            from fastembed import TextEmbedding  # imported here so Step 1/2 need no install

            # MODEL_CACHE_DIR lets a web host keep the downloaded model next to the code.
            embedder = TextEmbedding(
                model_name=MODEL_NAME,
                cache_dir=os.environ.get("MODEL_CACHE_DIR") or None,
                threads=1,  # small servers have little CPU
            )
        self.embedder = embedder
        # Embed every rule ONCE, up front. Rule text includes the title for extra context.
        texts = [f"{r['title']}: {r['text']}" for r in rules]
        self.rule_vectors = _normalize(list(self.embedder.embed(texts)))

    def search(self, question, k=3):
        """Return the k closest (score, rule) pairs, best first."""
        q_vector = _normalize(list(self.embedder.embed([question])))[0]
        scores = self.rule_vectors @ q_vector
        best = np.argsort(-scores)[:k]
        return [(round(float(scores[i]), 3), self.rules[i]) for i in best]


if __name__ == "__main__":
    # Try it:  python3 retriever_embed.py "Is it okay to play music at midnight?"
    import sys

    from retriever import load_rules

    question = " ".join(sys.argv[1:]) or "Is it okay to play music at midnight?"
    retriever = EmbeddingRetriever(load_rules("data/rules.txt"))
    print(f"Question: {question}")
    for score, rule in retriever.search(question):
        print(f"  {rule['id']} (similarity {score}): {rule['title']} - {rule['text']}")
