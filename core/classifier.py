CLASSIFICATION_THRESHOLDS = {
    "anime": (2000000, 1000000, 500000),
    "movie": (30000, 15000, 5000),
    "show": (15000, 5000, 1000),
    "music": (2000000, 1000000, 500000),
    "book": (5000, 3000, 1000),
}

NORMALIZATION_LIMITS = {
    "Movie": 30000,
    "TV Show": 15000,
    "Anime": 2500000,
    "Artist/Band": 5000000,
    "Book": 5000,
}


def classify_media(data):
    """Classify a media item as Mainstream, Popular, Lesser Known, or Niche."""
    if "error" in data:
        return data["error"]

    engagement = data.get("engagement") or 0
    media_type = data.get("media_type")
    thresholds = CLASSIFICATION_THRESHOLDS.get(media_type)
    if thresholds is None:
        return "Unknown media type."

    mainstream_min, popular_min, lesser_known_min = thresholds
    if engagement >= mainstream_min:
        return "Mainstream"
    if engagement >= popular_min:
        return "Popular"
    if engagement >= lesser_known_min:
        return "Lesser Known"
    return "Niche"


def normalize(engagement, media_type):
    """Normalize engagement onto a 0-100 popularity percentage."""
    upper_limit = NORMALIZATION_LIMITS.get(media_type, 1000)
    safe_engagement = max(float(engagement or 0), 0.0)
    normalized_score = (safe_engagement / upper_limit) * 100
    return min(normalized_score, 100.0)


if __name__ == "__main__":
    from data_fetchers.movie_api import get_movie_data

    live_data = get_movie_data("Top Gun")

    print(f"Data:{live_data}")
    print(f"Verdict:{classify_media(live_data)}")