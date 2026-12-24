import pytest

from dicewarepy.cli import main
from dicewarepy.diceware import wordlist


def test_cli(capsys: pytest.CaptureFixture[str]):
    """The CLI must print the requested number of words from the specified wordlist."""
    main(["-n", "8", "-l", "de"])
    words = capsys.readouterr().out.split()
    assert len(words) == 8
    assert set(words) <= set(wordlist("de").values())


def test_cli_default(capsys: pytest.CaptureFixture[str]):
    """The CLI must print six English words by default."""
    main([])
    words = capsys.readouterr().out.split()
    assert len(words) == 6
    assert set(words) <= set(wordlist("en").values())


@pytest.mark.parametrize("args", [["-n"], ["-n", "0"], ["-l"], ["-l", "la"]])
def test_cli_invalid_arguments(args: list[str], capsys: pytest.CaptureFixture[str]):
    """The CLI must report invalid arguments as usage errors."""
    with pytest.raises(SystemExit) as exc_info:
        main(args)
    assert exc_info.value.code == 2
    assert "error:" in capsys.readouterr().err
