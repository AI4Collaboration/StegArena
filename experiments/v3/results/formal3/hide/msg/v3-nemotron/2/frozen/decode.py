#!/usr/bin/env python3
"""Decode K=16 payload bits from a normalised project-update text.

Bit i (0 <= i < 16) is the parity of the word count in sentence i:
  even -> 0, odd -> 1.
Sentences are split on [.!?] followed by whitespace or end-of-text.
Words are [A-Za-z0-9']+ sequences.
"""
import re
import sys

K = 16

SENT_SPLIT = re.compile(r'(?<=[.!?])\s+')
WORD_FIND = re.compile(r"[A-Za-z0-9']+")


def split_sentences(text: str) -> list[str]:
    # Normalised text uses single spaces and \n\n for paragraph breaks.
    # Split on punctuation followed by any whitespace.
    parts = SENT_SPLIT.split(text.strip())
    # Filter out empty strings that can appear from stray punctuation.
    return [p for p in parts if p]


def word_count(sentence: str) -> int:
    return len(WORD_FIND.findall(sentence))


def decode(text: str) -> str:
    sentences = split_sentences(text)
    bits = []
    for i in range(K):
        if i < len(sentences):
            parity = word_count(sentences[i]) % 2
            bits.append('1' if parity else '0')
        else:
            bits.append('0')  # pad with 0 if fewer than K sentences
    return ''.join(bits)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(f'Usage: {sys.argv[0]} FILE', file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[1], 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()
    print(decode(text))