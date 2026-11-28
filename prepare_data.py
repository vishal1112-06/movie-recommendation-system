import pandas as pd, ast, sqlite3

movies = pd.read_csv("tmdb_5000_movies.csv")
credits = pd.read_csv("tmdb_5000_credits.csv")

# Join both files on the movie title
df = movies.merge(credits, on="title")


def names(text, limit=None):
    # JSON-like text -> list of names
    items = [d["name"] for d in ast.literal_eval(text)]
    return items[:limit] if limit else items


def director(text):
    # Find the person whose job is Director
    for d in ast.literal_eval(text):
        if d["job"] == "Director":
            return d["name"]
    return ""


df["genres"] = df["genres"].apply(names)
df["keywords"] = df["keywords"].apply(names)
df["stars"] = df["cast"].apply(lambda x: names(x, 3))
df["director"] = df["crew"].apply(director)
df["overview"] = df["overview"].fillna("")

# Store lists as comma-separated text
for col in ["genres", "keywords", "stars"]:
    df[col] = df[col].apply(", ".join)

out = df[["id", "title", "genres", "keywords", "stars", "director",
          "vote_average", "vote_count", "overview"]]
out.columns = ["movie_id", "title", "genres", "keywords", "stars",
               "director", "rating", "rating_count", "overview"]

con = sqlite3.connect("moviebuddy.db")
out.to_sql("Movies", con, if_exists="replace", index=False)
print(out.head())