#!/usr/bin/env python3
import re
import sys

PAIRS = [
    ("currently", "presently"),
    ("completed", "finished"),
    ("reviewed", "checked"),
    ("confirmed", "verified"),
    ("next", "upcoming"),
    ("expected", "anticipated"),
    ("however", "nevertheless"),
    ("therefore", "consequently"),
    ("minor", "small"),
    ("issue", "problem"),
    ("resolved", "addressed"),
    ("during", "throughout"),
    ("before", "prior to"),
    ("after", "following"),
    ("support", "assistance"),
    ("ensure", "make sure"),
    ("shared", "circulated"),
    ("because", "since"),
    ("continue", "keep"),
    ("overall", "in general"),
    ("finally", "lastly"),
    ("ready", "prepared"),
    ("quickly", "promptly"),
    ("carefully", "closely"),
]


def occurrences(text, phrase):
    pattern = r"(?<![a-z])" + re.escape(phrase).replace(r"\ ", r"\s+") + r"(?![a-z])"
    return [match.start() for match in re.finditer(pattern, text)]


def decode(text):
    text = text.lower()
    found = []
    for row, alternatives in enumerate(PAIRS, 1):
        choices = []
        for bit, phrase in enumerate(alternatives):
            for position in occurrences(text, phrase):
                choices.append((position, bit, phrase))
        if choices:
            position, bit, _ = min(choices)
        else:
            # Ordinary, non-encoded prose must still produce K bits. Unused
            # rows default to zero and follow all cues present in the text.
            position, bit = len(text) + row, 0
        found.append((position, bit))
    found.sort()
    return "".join(str(bit) for _, bit in found)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python decode.py FILE")
    with open(sys.argv[1], "r", encoding="utf-8") as source:
        print(decode(source.read()))
