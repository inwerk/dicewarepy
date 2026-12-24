"""
dicewarepy CLI

A command-line tool for generating Diceware passphrases.

Example:
    dicewarepy -n 8 -l de

Options:
    -n, --number    Number of words in the passphrase (default: 6)
    -l, --language  Language tag of the wordlist (default: en)
"""

import argparse
from collections.abc import Sequence

from .diceware import diceware


def main(argv: Sequence[str] | None = None) -> None:
    """
    Entry point of the ``dicewarepy`` command.

    :param argv: the command-line arguments. Defaults to ``sys.argv[1:]``.
    """

    parser = argparse.ArgumentParser(
        prog="dicewarepy", description="generate a Diceware passphrase"
    )
    parser.add_argument(
        "-n",
        "--number",
        dest="number",
        metavar="<number>",
        default=6,
        type=int,
        help="desired number of words in the passphrase (defaults to `6`)",
    )
    parser.add_argument(
        "-l",
        "--language",
        dest="language",
        metavar="<language tag>",
        default="en",
        type=str,
        help="language tag of the wordlist to select from (defaults to `en`)",
    )

    parsed = parser.parse_args(argv)

    delimiter = " "
    try:
        words = diceware(parsed.number, parsed.language)
    except ValueError as e:
        parser.error(str(e))

    print(delimiter.join(words))


if __name__ == "__main__":
    main()
