import os
import requests
from dotenv import load_dotenv

load_dotenv()


def _fetch_tmdb_media(endpoint, query, media_type, title_key, not_found_message):
    """Fetch the most-engaged movie or TV show matching query from TMDB."""
    token = os.getenv("TMDB_API_KEY")
    if not token:
        return {"error": "Missing TMDB_API_KEY in environment"}

    url = f"https://api.themoviedb.org/3/search/{endpoint}"
    params = {"api_key": token, "query": query}

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as exc:
        return {"error": f"TMDB API request failed: {exc}"}

    if response.status_code != 200:
        return {"error": f"API request failed with status code {response.status_code}"}

    results = response.json().get("results", [])
    if not results:
        return {"error": not_found_message}

    info = max(results, key=lambda x: x.get("vote_count") or 0)
    poster_path = info.get("poster_path")
    return {
        "title": info.get(title_key),
        "image": f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else None,
        "score": info.get("vote_average") or 0,
        "engagement": int(info.get("vote_count") or 0),
        "media_type": media_type,
    }


def get_movie_data(movie_name):
    """Fetch movie popularity and rating data from TMDB."""
    return _fetch_tmdb_media("movie", movie_name, "movie", "title", "Movie not found")


def get_show_data(show_name):
    """Fetch TV show popularity and rating data from TMDB."""
    return _fetch_tmdb_media("tv", show_name, "show", "name", "Show not found")


if __name__ == "__main__":
    print("Testing a mainstream movie:")
    print(get_movie_data("Inception"))

    print("\nTesting a TV show:")
    print(get_show_data("breaking bad"))