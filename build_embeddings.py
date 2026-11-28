import sqlite3
import numpy as np
import pandas as pd
from fastembed import TextEmbedding

movies = pd.read_sql("SELECT * FROM Movies", sqlite3.connect("moviebuddy.db"))

# One text per movie: title, genres, keywords and plot
docs = [f"{r.title}. Genres: {r.genres}. Keywords: {r.keywords}. Plot: {r.overview}"
        for r in movies.itertuples()]

# Pre-trained transformer model (about 70 MB, downloaded once)
model = TextEmbedding("BAAI/bge-small-en-v1.5")
vecs = np.array(list(model.embed(docs, batch_size=64)), dtype="float32")

# Normalise so that a dot product equals cosine similarity
vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
np.save("embeddings.npy", vecs)
print("Saved embeddings:", vecs.shape)