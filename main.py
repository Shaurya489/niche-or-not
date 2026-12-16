from core.classifier import classify_media
from data_fetchers.anime_api import get_anime_data
from data_fetchers.books_api import get_book_data
from data_fetchers.movie_api import get_movie_data, get_show_data
from data_fetchers.spotify_api import get_artist_data

CLI_FETCHERS = {
    "anime": get_anime_data,
    "movie": get_movie_data,
    "show": get_show_data,
    "tv show": get_show_data,
    "artist": get_artist_data,
    "music": get_artist_data,
    "book": get_book_data,
}


def main():
    """Run the interactive CLI prompt for Niche or Not."""
    print("Choose a category: Anime, Movie, TV Show, Artist, Book")
    choice = input("Enter your choice: ").strip().lower()
    fetcher = CLI_FETCHERS.get(choice)
    if fetcher is None:
        print("Invalid Choice")
        return

    query = input(f"Enter your {choice}: ").strip()
    if not query:
        print("Please enter a title")
        return

    live_data = fetcher(query)
    print(classify_media(live_data))


if __name__ == "__main__":
    main()