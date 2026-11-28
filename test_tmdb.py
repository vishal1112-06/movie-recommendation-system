import requests

key = open("tmdb_key.txt").read().strip()
print("key length:", len(key))  # a normal API key is 32 characters

try:
    r = requests.get("https://api.themoviedb.org/3/movie/19995",
                     params={"api_key": key}, timeout=10)
    print("status:", r.status_code)
    print("poster_path:", r.json().get("poster_path"))
    print("message:", r.json().get("status_message"))
except Exception as e:
    print("network error:", e)