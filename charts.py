import matplotlib.pyplot as plt
from engine import movies, recommend

# 1. Distribution of movie ratings
plt.figure(figsize=(8, 5))
plt.hist(movies["rating"][movies["rating"] > 0], bins=20, color="steelblue")
plt.title("Distribution of Movie Ratings")
plt.xlabel("Rating")
plt.ylabel("Number of movies")
plt.tight_layout()
plt.savefig("chart1_ratings.png")
plt.close()

# 2. Top 10 genres by number of movies
genres = movies["genres"].str.split(", ").explode()
top_genres = genres[genres != ""].value_counts().head(10)
plt.figure(figsize=(8, 5))
top_genres.sort_values().plot(kind="barh", color="darkorange")
plt.title("Top 10 Genres")
plt.xlabel("Number of movies")
plt.tight_layout()
plt.savefig("chart2_genres.png")
plt.close()

# 3. Top 10 highest rated movies (at least 1000 votes)
top = movies[movies["rating_count"] >= 1000].nlargest(10, "rating")
plt.figure(figsize=(9, 5))
plt.barh(top["title"], top["rating"], color="seagreen")
plt.gca().invert_yaxis()
plt.xlim(7, 9)
plt.title("Top 10 Rated Movies (1000+ votes)")
plt.xlabel("Rating")
plt.tight_layout()
plt.savefig("chart3_top_movies.png")
plt.close()

# 4. Recommendations for one movie (sample result)
recs = recommend("Avatar")
plt.figure(figsize=(9, 4))
plt.barh(recs["title"], recs["rating"], color="purple")
plt.gca().invert_yaxis()
plt.xlim(7, 8.2)  # zoom in so the differences are visible
plt.title("Recommendations for Avatar")
plt.xlabel("Rating")
plt.tight_layout()
plt.savefig("chart4_recommendations.png")
plt.close()

print("4 charts saved in this folder")