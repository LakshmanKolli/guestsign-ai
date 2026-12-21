"""
Downloads the search model ONCE, while the website is being built, so it is already on the
server when the first guest arrives. Used by the build command in render.yaml.
"""

import os

from fastembed import TextEmbedding

from retriever_embed import MODEL_NAME

cache_dir = os.environ.get("MODEL_CACHE_DIR") or None
model = TextEmbedding(model_name=MODEL_NAME, cache_dir=cache_dir, threads=1)
vectors = list(model.embed(["warm up"]))
print(f"Model ready: {MODEL_NAME}, vector size {len(vectors[0])}, cache folder: {cache_dir}")
