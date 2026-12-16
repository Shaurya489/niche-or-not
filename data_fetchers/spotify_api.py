import os
import requests
from dotenv import load_dotenv

load_dotenv()


def _get_deezer_artist_image(artist_name):
    """Fetch an artist portrait URL from Deezer, returning None if unavailable."""
    try:
        response = requests.get(
            "https://api.deezer.com/search/artist",
            params={"q": artist_name},
            timeout=10,
        )
        if response.status_code != 200:
            return None
        deezer_results = response.json().get("data", [])
        if not deezer_results:
            return None
        return deezer_results[0].get("picture_xl")
    except (requests.RequestException, ValueError):
        return None


def get_artist_data(artist_name):
    """Fetch artist listener count from Last.fm and image from Deezer."""
    api_key = os.getenv("LASTFM_API_KEY")
    if not api_key:
        return {"error": "Missing LASTFM_API_KEY in environment"}

    try:
        response = requests.get(
            "https://ws.audioscrobbler.com/2.0/",
            params={
                "method": "artist.search",
                "artist": artist_name,
                "api_key": api_key,
                "format": "json",
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return {"error": f"Artist API request failed: {exc}"}

    if response.status_code != 200:
        return {"error": f"API request failed with status code {response.status_code}"}

    data = response.json()
    results = data.get("results", {}).get("artistmatches", {}).get("artist", [])
    if not results:
        return {"error": "Artist not found"}

    artist_info = results[0]
    artist_image = _get_deezer_artist_image(artist_name)

    return {
        "title": artist_info.get("name"),
        "image": artist_image,
        "engagement": int(artist_info.get("listeners") or 0),
        "media_type": "music",
    }


if __name__ == "__main__":
    print("Testing a mainstream artist:")
    print(get_artist_data("Nirvana"))

    print("\nTesting another artist:")
    print(get_artist_data("Taylor Swift"))