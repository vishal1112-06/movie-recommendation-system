import os
import numpy as np
import pandas as pd
import sqlite3
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load movies from the database
con = sqlite3.connect("moviebuddy.db")
movies = pd.read_sql("SELECT * FROM Movies", con)
if "overview" not in movies.columns:
    movies["overview"] = ""
movies["overview"] = movies["overview"].fillna("")


def make_tags(row):
    # Combine genres, keywords, stars and director into one text
    parts = (row["genres"].split(", ") + row["keywords"].split(", ")
             + row["stars"].split(", ") + [row["director"]])
    # Remove spaces inside names so "Sam Worthington" stays one token
    return " ".join(p.replace(" ", "").lower() for p in parts if p)


movies["tags"] = movies.apply(make_tags, axis=1)

# Turn each movie's tags into a vector of word counts
vectorizer = CountVectorizer(max_features=5000)
vectors = vectorizer.fit_transform(movies["tags"])

# Keyword model (TF-IDF), used only as a fallback for AI Search
docs = (movies["overview"] + " " + movies["genres"].str.replace(",", " ")
        + " " + movies["keywords"].str.replace(",", " "))
nlp_vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2),
                          min_df=2, sublinear_tf=True)
nlp_matrix = nlp_vec.fit_transform(docs)
nlp_terms = nlp_vec.get_feature_names_out()

# Semantic model: movie embeddings made by build_embeddings.py
EMB = np.load("embeddings.npy") if os.path.exists("embeddings.npy") else None
if EMB is not None and len(EMB) != len(movies):
    EMB = None  # database changed, embeddings are out of date
_model = None


def embed_query(text):
    # Turn the user's sentence into a meaning vector (model loads on first use)
    global _model
    if _model is None:
        from fastembed import TextEmbedding
        _model = TextEmbedding("BAAI/bge-small-en-v1.5")
    prefix = "Represent this sentence for searching relevant passages: "
    v = np.array(list(_model.embed([prefix + text])), dtype="float32")[0]
    return v / np.linalg.norm(v)


def recommend(title, n=5, min_votes=500):
    # Find the movie by title (case-insensitive)
    match = movies[movies["title"].str.lower() == title.lower()]
    if match.empty:
        return "Movie not found"
    idx = match.index[0]

    # Similarity of this movie to every other movie
    scores = cosine_similarity(vectors[idx], vectors).flatten()

    # Take the 200 most similar (skip position 0, the movie itself)
    candidates = scores.argsort()[::-1][1:201]
    pool = movies.iloc[candidates]

    # Keep only movies with enough votes, then rank by rating
    pool = pool[pool["rating_count"] >= min_votes]
    return pool.sort_values("rating", ascending=False).head(n)[
        ["title", "genres", "director", "rating"]]


def recommend_for_user(liked_titles, n=5, min_votes=500):
    # Find the rows of the movies the user liked
    liked = [t.lower() for t in liked_titles]
    idxs = list(movies[movies["title"].str.lower().isin(liked)].index)
    if not idxs:
        return "None of those movies were found"

    # User profile = average of the liked movies' vectors
    profile = np.asarray(vectors[idxs].mean(axis=0))

    # Similarity of the profile to every movie
    scores = cosine_similarity(profile, vectors).flatten()

    # Best matches first, excluding movies the user already liked
    seen = set(idxs)
    order = [i for i in scores.argsort()[::-1] if i not in seen][:50]

    # Same quality filter as before
    pool = movies.iloc[order]
    pool = pool[pool["rating_count"] >= min_votes]
    return pool.sort_values("rating", ascending=False).head(n)[
        ["title", "genres", "director", "rating"]]


def semantic_search(query, n=10, min_votes=50):
    # AI Search using meaning: compare the sentence with every movie embedding
    q = embed_query(query)
    sims = EMB @ q  # cosine similarity (all vectors are normalised)
    order = sims.argsort()[::-1][:60]
    pool = movies.iloc[order].copy()
    pool["match"] = sims[order]
    pool = pool[pool["rating_count"] >= min_votes]
    if pool.empty:
        return "No matches found."

    # Mostly meaning, with a small bonus for good ratings
    pool["final"] = 0.85 * pool["match"] + 0.15 * pool["rating"] / 10
    pool = pool.sort_values("final", ascending=False).head(n).copy()
    pool["why"] = ["Plot similarity %.2f" % m for m in pool["match"]]
    return pool[["title", "genres", "director", "rating", "why"]]


def matched_terms(i, q, k=3):
    # Words from the user's text that made this movie match
    overlap = nlp_matrix[i].multiply(q).tocoo()
    best = sorted(zip(overlap.data, overlap.col), reverse=True)[:k]
    return ", ".join(nlp_terms[c] for _, c in best)


def keyword_search(query, n=10, min_votes=100):
    # Fallback AI Search using TF-IDF word matching
    q = nlp_vec.transform([query])
    if q.nnz == 0:
        return "Could not understand that. Describe the plot, mood or genre."
    scores = cosine_similarity(q, nlp_matrix).flatten()
    order = scores.argsort()[::-1][:100]
    pool = movies.iloc[order].copy()
    pool["match"] = scores[order]
    pool = pool[(pool["rating_count"] >= min_votes) & (pool["match"] > 0)]
    if pool.empty:
        return "No matches found."
    pool["final"] = (0.75 * pool["match"] / pool["match"].max()
                     + 0.25 * pool["rating"] / 10)
    pool = pool.sort_values("final", ascending=False).head(n).copy()
    pool["why"] = [matched_terms(i, q, 3) for i in pool.index]
    return pool[["title", "genres", "director", "rating", "why"]]


def ai_search(query, n=10):
    # Use the semantic model when available, otherwise fall back to keywords
    if EMB is not None:
        try:
            return semantic_search(query, n)
        except Exception as e:
            print("Semantic search failed, using keywords:", e)
    return keyword_search(query, n)


if __name__ == "__main__":
    print(recommend("Avatar"))
    for q in ["romance between two guys", "funny space adventure with robots"]:
        print("\n", q)
        print(ai_search(q, 5))