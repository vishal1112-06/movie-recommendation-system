import numpy as np
import pandas as pd
import sqlite3
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load movies from the database
con = sqlite3.connect("moviebuddy.db")
movies = pd.read_sql("SELECT * FROM Movies", con)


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


def recommend(title, n=5, min_votes=500):
    # Find the movie by title (case-insensitive)
    match = movies[movies["title"].str.lower() == title.lower()]
    if match.empty:
        return "Movie not found"
    idx = match.index[0]

    # Similarity of this movie to every other movie
    scores = cosine_similarity(vectors[idx], vectors).flatten()

    # Take the 50 most similar (skip position 0, the movie itself)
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


if __name__ == "__main__":
    print(recommend("Avatar"))
    print(recommend_for_user(["Avatar", "The Dark Knight", "Inception"]))