import json
import os
import time
import requests
from concurrent.futures import ThreadPoolExecutor
from engine import movies

key = open("tmdb_key.txt").read().strip()
OUT = "posters.json"
posters = json.load(open(OUT)) if os.path.exists(OUT) else {}


def fetch(movie_id):
    # Ask TMDB for one poster path. Returns (id, path), or (id, None) on failure
    mid = str(movie_id)
    for _ in range(3):
        try:
            r = requests.get(f"https://api.themoviedb.org/3/movie/{mid}",
                             params={"api_key": key}, timeout=10)
            if r.status_code == 200:
                return mid, r.json().get("poster_path") or ""
            if r.status_code == 429:  # too many requests, wait and retry
                time.sleep(2)
                continue
            return mid, ""  # movie not found on TMDB
        except Exception:
            time.sleep(1)
    return mid, None  # failed, will be retried on the next run


todo = [m for m in movies["movie_id"].tolist() if str(m) not in posters]
print(f"{len(todo)} posters to fetch...")

done = 0
with ThreadPoolExecutor(12) as pool:
    for mid, path in pool.map(fetch, todo):
        if path is not None:
            posters[mid] = path
        done += 1
        if done % 200 == 0:
            print(done, "done")
            json.dump(posters, open(OUT, "w"))  # save progress

json.dump(posters, open(OUT, "w"))
print("Saved", len(posters), "posters to", OUT)