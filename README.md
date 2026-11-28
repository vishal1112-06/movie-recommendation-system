# MovieBuddy: Movie Recommendation System

A content-based movie recommendation system built with Python, scikit-learn, SQLite and Flask.
It recommends movies similar to a chosen movie, and builds a taste profile from several liked movies.

**Live demo:** https://movie-recommendation-system-uogj.onrender.com
(The free server sleeps when idle, so the first load can take up to a minute.)

## How it works
1. `prepare_data.py` merges the TMDB movie and credits files and stores genres, keywords, top 3 cast and director in SQLite.
2. `engine.py` combines these into one "tags" text per movie and converts it into vectors with CountVectorizer.
3. Cosine similarity finds the movies closest to a chosen movie.
4. For a user profile, the vectors of the liked movies are averaged and compared with every movie.
5. Results are filtered to movies with at least 500 votes, then ranked by rating.

## Features
- Similar-movie search with autocomplete
- Personalized picks from several liked movies
- Dataset charts (rating distribution, top genres, top rated movies)
- Animated web interface with movie posters

## Tech stack
Python, pandas, scikit-learn, SQLite, Flask, HTML/CSS/JavaScript

## Project files
| File | Purpose |
|------|---------|
| `prepare_data.py` | Cleans the CSV data and saves it to `moviebuddy.db` |
| `engine.py` | Vectorization, similarity and recommendation logic |
| `charts.py` | Creates the four result charts |
| `fetch_posters.py` | Saves TMDB poster paths to `posters.json` |
| `server.py` | Flask server and API |
| `static/index.html` | Web interface |
| `app.py` | Optional Streamlit dashboard |

## Run locally
```
pip install -r requirements.txt
python server.py
```
Open http://127.0.0.1:5000

To rebuild the database, download the TMDB 5000 dataset from Kaggle, place `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` in the project folder, and run `python prepare_data.py`.

## Results
![Rating distribution](chart1_ratings.png)
![Top genres](chart2_genres.png)

## Limitations
- The dataset has about 4,800 movies and few Indian films.
- Recommendations use only movie content, not other users' ratings.

## Credits
- Dataset: [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) on Kaggle
- This product uses the TMDB API but is not endorsed or certified by TMDB.

## Author
Vishal, B.E. Computer Science and Engineering, Sapthagiri NPS University. Mini project for the Python course.