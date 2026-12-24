import itertools
import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from unittest.mock import patch

import pytest

from dicewarepy.diceware import _load_wordlist, wordlist


@pytest.fixture(autouse=True)
def clear_wordlist_cache():
    _load_wordlist.cache_clear()
    yield
    # Do not leak word lists loaded from mocked files into other tests.
    _load_wordlist.cache_clear()


@pytest.mark.parametrize("language", ["en", "fr", "de", "es"])
def test_wordlist(language):
    """The ``wordlist`` function must return a mapping and its entries must be strings."""
    wordlist_dict = wordlist(language)
    assert isinstance(wordlist_dict, Mapping)
    for entry in wordlist_dict:
        assert isinstance(entry, str)


@pytest.mark.parametrize("language", ["en", "fr", "de", "es"])
def test_wordlist_length(language):
    """The wordlist must contain 7776 entries."""
    assert len(wordlist(language=language)) == 7776


@pytest.mark.parametrize("language", ["en", "fr", "de", "es"])
def test_wordlist_keys(language):
    """The wordlist must contain all keys from 11111 to 66666 in insertion order, each 5 digits long and only digits 1-6."""
    wordlist_dict = wordlist(language=language)
    expected_keys = ["".join(p) for p in itertools.product("123456", repeat=5)]
    actual_keys = list(wordlist_dict.keys())
    assert actual_keys == expected_keys


@pytest.mark.parametrize(
    "language, key, expected_word",
    [
        ("en", "53434", "security"),
        ("fr", "24363", "cube"),
        ("de", "16622", "bombensicher"),
        ("es", "62354", "seguridad"),
    ],
)
def test_wordlist_expected_words(language: str, key: str, expected_word: str):
    """Each wordlist must return the correct word for a given key."""
    assert wordlist(language=language)[key] == expected_word


def test_wordlist_language_default():
    """The ``wordlist`` function must use the English wordlist by default."""
    assert wordlist()["53434"] == "security"


@pytest.mark.parametrize("language", ["EN", "En", "eN"])
def test_wordlist_language_case_insensitive(language: str):
    """The ``wordlist`` function must treat the language parameter case-insensitively."""
    assert wordlist(language=language)["53434"] == "security"


@pytest.mark.parametrize("invalid_language", [1, 1.5, None])
def test_wordlist_language_not_string(invalid_language: object):
    """The ``wordlist`` function must raise a TypeError when the language is not a string."""
    with pytest.raises(TypeError):
        wordlist(language=invalid_language)  # type: ignore


def test_wordlist_language_invalid():
    """The ``wordlist`` function must raise a ValueError for an invalid language tag."""
    with pytest.raises(ValueError):
        wordlist(language="la")


def test_wordlist_file_not_found():
    """The ``wordlist`` function must raise a FileNotFoundError if the word list file does not exist."""
    with patch("importlib.resources.files") as mock_files:
        mock_files.return_value.joinpath.return_value.open.side_effect = (
            FileNotFoundError
        )
        with pytest.raises(FileNotFoundError):
            wordlist()


def test_wordlist_runtime_error():
    """The ``wordlist`` function must raise a RuntimeError if an error occurs while reading the word list file."""
    with (
        patch("dicewarepy.diceware.csv.DictReader", side_effect=OSError),
        pytest.raises(RuntimeError),
    ):
        wordlist()


def test_wordlist_cache():
    """The ``wordlist`` function must cache the word list after the first call."""
    with patch("importlib.resources.files") as mock_files:
        # First call to wordlist should read the file and cache it.
        wordlist(language="en")
        mock_files.assert_called_once()

        # Second call to wordlist should use the cache and not read the file again.
        wordlist(language="en")
        mock_files.assert_called_once()  # still only called once


def test_wordlist_cache_shared():
    """Equivalent calls to ``wordlist`` must share the same cache entry."""
    assert wordlist() is wordlist("en")
    assert wordlist("en") is wordlist(language="EN")


def test_wordlist_read_only():
    """The cached word list must not be modifiable by callers."""
    with pytest.raises(TypeError):
        wordlist()["53434"] = "modified"  # type: ignore


def test_wordlist_encoding_independent_of_locale():
    """The word lists must be read as UTF-8, even if the default encoding is a different one."""
    env = os.environ | {
        "LC_ALL": "C",
        "PYTHONCOERCECLOCALE": "0",
        "PYTHONPATH": str(Path(__file__).parents[1] / "src"),
        "PYTHONUTF8": "0",
    }
    code = (
        "from dicewarepy.diceware import wordlist; "
        "print(ascii('rid\\xedculo' in wordlist('es').values()))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        check=False,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "True"
