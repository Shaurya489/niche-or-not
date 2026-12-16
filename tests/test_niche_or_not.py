import io
import os
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

from streamlit.testing.v1 import AppTest

from core.classifier import classify_media, normalize
from data_fetchers.anime_api import get_anime_data
from data_fetchers.books_api import get_book_data
from data_fetchers.movie_api import get_movie_data, get_show_data
from data_fetchers.spotify_api import get_artist_data
import main

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def _mock_response(status_code=200, payload=None):
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = payload or {}
    return response


class BookFetcherTests(unittest.TestCase):
    @patch("data_fetchers.books_api.requests.get")
    def test_includes_already_read_count_and_handles_missing_cover_and_author(self, mock_get):
        mock_get.return_value = _mock_response(
            200,
            {
                "docs": [
                    {
                        "title": "Obscure Book",
                        "want_to_read_count": 10,
                        "already_read_count": 200,
                        "ratings_count": 5,
                        "ratings_average": 4.2,
                        "cover_i": None,
                        "author_name": [],
                    }
                ]
            },
        )

        result = get_book_data("Obscure Book")
        self.assertEqual(result["engagement"], 215)
        self.assertIsNone(result["image"])
        self.assertEqual(result["author"], "Unknown")
        self.assertEqual(result["score"], 8.4)


class ArtistFetcherTests(unittest.TestCase):
    @patch.dict(os.environ, {"LASTFM_API_KEY": "test-key"})
    @patch("data_fetchers.spotify_api.requests.get")
    def test_handles_empty_deezer_results_without_index_error(self, mock_get):
        mock_get.side_effect = [
            _mock_response(
                200,
                {
                    "results": {
                        "artistmatches": {
                            "artist": [{"name": "Hidden Gem", "listeners": "1234"}]
                        }
                    }
                },
            ),
            _mock_response(200, {"data": []}),
        ]

        result = get_artist_data("Hidden Gem")
        self.assertEqual(result["title"], "Hidden Gem")
        self.assertEqual(result["engagement"], 1234)
        self.assertIsNone(result["image"])

    @patch.dict(os.environ, {}, clear=True)
    def test_returns_clear_error_when_lastfm_key_missing(self):
        result = get_artist_data("Nirvana")
        self.assertIn("LASTFM_API_KEY", result["error"])


class MovieAndShowFetcherTests(unittest.TestCase):
    @patch.dict(os.environ, {"TMDB_API_KEY": "test-key"})
    @patch("data_fetchers.movie_api.requests.get")
    def test_picks_most_voted_movie_and_handles_missing_poster(self, mock_get):
        mock_get.return_value = _mock_response(
            200,
            {
                "results": [
                    {
                        "title": "Dune (Short)",
                        "poster_path": None,
                        "vote_average": 5.0,
                        "vote_count": 2,
                    },
                    {
                        "title": "Dune",
                        "poster_path": None,
                        "vote_average": 8.0,
                        "vote_count": 12000,
                    },
                ]
            },
        )

        result = get_movie_data("Dune")
        self.assertEqual(result["title"], "Dune")
        self.assertEqual(result["engagement"], 12000)
        self.assertIsNone(result["image"])

    @patch.dict(os.environ, {"TMDB_API_KEY": "test-key"})
    @patch("data_fetchers.movie_api.requests.get")
    def test_get_show_data_returns_show_media_type(self, mock_get):
        mock_get.return_value = _mock_response(
            200,
            {
                "results": [
                    {
                        "name": "Breaking Bad",
                        "poster_path": "/bb.jpg",
                        "vote_average": 8.9,
                        "vote_count": 16000,
                    }
                ]
            },
        )

        result = get_show_data("Breaking Bad")
        self.assertEqual(result["media_type"], "show")
        self.assertEqual(result["image"], "https://image.tmdb.org/t/p/w500/bb.jpg")


class AnimeFetcherTests(unittest.TestCase):
    @patch("data_fetchers.anime_api.requests.get")
    def test_handles_none_members_and_missing_nested_images(self, mock_get):
        mock_get.return_value = _mock_response(
            200,
            {
                "data": [
                    {"title": "Rare OVA", "members": None, "images": None, "score": None}
                ]
            },
        )

        result = get_anime_data("Rare OVA")
        self.assertEqual(result["engagement"], 0)
        self.assertIsNone(result["image"])
        self.assertEqual(result["score"], 0)


class ClassifierAndCliTests(unittest.TestCase):
    def test_classify_handles_none_engagement(self):
        self.assertEqual(classify_media({"media_type": "movie", "engagement": None}), "Niche")

    def test_normalize_clamps_range(self):
        self.assertEqual(normalize(60000, "Movie"), 100.0)
        self.assertEqual(normalize(None, "Movie"), 0.0)

    @patch("builtins.input", side_effect=["Anime", "Serial Experiments Lain"])
    @patch("sys.stdout", new_callable=io.StringIO)
    def test_cli_lowercases_choice(self, mock_stdout, _mock_input):
        with patch.dict(
            main.CLI_FETCHERS,
            {"anime": lambda _q: {"media_type": "anime", "engagement": 100}},
        ):
            main.main()
        self.assertIn("Niche", mock_stdout.getvalue())


class StreamlitAppTests(unittest.TestCase):
    @patch("data_fetchers.books_api.requests.get")
    def test_app_renders_book_without_image_and_shows_score(self, mock_get):
        mock_get.return_value = _mock_response(
            200,
            {
                "docs": [
                    {
                        "title": "Test Book",
                        "want_to_read_count": 500,
                        "already_read_count": 400,
                        "ratings_count": 100,
                        "ratings_average": 4.25,
                        "cover_i": None,
                        "author_name": ["Jane Doe"],
                    }
                ]
            },
        )
        at = AppTest.from_file(APP_PATH).run()
        at.selectbox[0].set_value("Book").run()
        at.text_input[0].set_value("Test Book").run()
        at.button[0].click().run()

        self.assertEqual(len(at.exception), 0)
        rendered_text = " ".join(m.value for m in at.markdown)
        self.assertIn("Author: Jane Doe", rendered_text)
        self.assertIn("Score: 8.5/10", rendered_text)


if __name__ == "__main__":
    unittest.main()
