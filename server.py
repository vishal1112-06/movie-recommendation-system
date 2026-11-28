import json
import os
from flask import Flask, jsonify, request, send_from_directory
from engine import movies, recommend, recommend_for_user, ai_search

app = Flask(__name__, static_folder="static")

# Poster paths saved earlier by fetch_posters.py
posters = json.load(open("posters.json")) if os.path.exists("posters.json") else {}
id_by_title = dict(zip(movies["title"], movies["movie_id"]))
IMG = "https://image.tmdb.org/t/p/w500"


def poster_url(title):
    # Build the full image link for a movie, or "" if we have none
    path = posters.get(str(id_by_title.get(title, "")), "")
    return IMG + path if path else ""


def to_list(df):
    # Convert a results table into a list of dicts for the web page
    if isinstance(df, str):
        return []
    return [{"title": r["title"],
             "genres": r["genres"].split(", ")[:3],
             "director": r["director"],
             "rating": round(float(r["rating"]), 1),
             "poster": poster_url(r["title"]),
             "why": r.get("why", "")}
            for r in df.to_dict("records")]


@app.route("/")
def home():
    return send_from_directory("static", "index.html")


@app.route("/api/titles")
def titles():
    return jsonify(sorted(movies["title"].tolist()))


@app.route("/api/top")
def top():
    # Top rated movies shown when the page first opens
    best = movies[movies["rating_count"] >= 3000].nlargest(10, "rating")
    return jsonify(to_list(best[["title", "genres", "director", "rating"]]))


@app.route("/api/similar")
def similar():
    title = request.args.get("title", "")
    return jsonify(to_list(recommend(title, 10)))


@app.route("/api/profile", methods=["POST"])
def profile():
    liked = request.get_json().get("liked", [])
    return jsonify(to_list(recommend_for_user(liked, 10)))


@app.route("/api/ask")
def ask():
    # AI Search: natural-language description -> movies
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    return jsonify(to_list(ai_search(q, 10)))


if __name__ == "__main__":
    app.run(debug=True)