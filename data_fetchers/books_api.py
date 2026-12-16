import requests


def _book_engagement(book):
    """Return total Open Library engagement count for a book document."""
    return (
        int(book.get("want_to_read_count") or 0)
        + int(book.get("already_read_count") or 0)
        + int(book.get("ratings_count") or 0)
    )


def get_book_data(book_name):
    """Fetch book popularity and rating data from Open Library."""
    url = "https://openlibrary.org/search.json"
    params = {
        "q": book_name,
        "fields": "cover_i,author_name,title,edition_count,want_to_read_count,already_read_count,ratings_count,ratings_average",
        "limit": 5,
    }

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as exc:
        return {"error": f"Book API request failed: {exc}"}

    if response.status_code != 200:
        return {"error": f"API request failed with status code {response.status_code}"}

    docs = response.json().get("docs", [])
    if not docs:
        return {"error": "Book not found"}

    book = max(docs, key=_book_engagement)
    engagement = _book_engagement(book)
    cover_id = book.get("cover_i")
    image = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg" if cover_id else None
    avg_rating = book.get("ratings_average")
    authors = book.get("author_name") or ["Unknown"]

    return {
        "title": book.get("title", "Unknown"),
        "image": image,
        "engagement": engagement,
        "author": authors[0],
        "score": round(float(avg_rating) * 2, 1) if avg_rating else 0,
        "media_type": "book",
    }