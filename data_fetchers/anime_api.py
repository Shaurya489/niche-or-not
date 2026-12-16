import requests


def get_anime_data(anime_name):
    """Fetch anime popularity and rating data from Jikan."""
    url = "https://api.jikan.moe/v4/anime"
    params = {"q": anime_name, "limit": 10}

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as exc:
        return {"error": f"Anime API request failed: {exc}"}

    if response.status_code != 200:
        return {"error": f"API request failed with status code {response.status_code}"}

    items = response.json().get("data") or []
    if not items:
        return {"error": "Anime not found"}

    anime_info = max(items, key=lambda x: x.get("members") or 0)
    images = anime_info.get("images") or {}
    jpg_images = images.get("jpg") or {}

    return {
        "title": anime_info.get("title"),
        "image": jpg_images.get("large_image_url"),
        "score": anime_info.get("score") or 0,
        "engagement": int(anime_info.get("members") or 0),
        "popularity_rank": anime_info.get("popularity"),
        "media_type": "anime",
    }


if __name__ == "__main__":
    print("Testing a mainstream anime:")
    print(get_anime_data("Naruto"))

    print("\nTesting another anime:")
    print(get_anime_data("Jujutsu Kaisen"))