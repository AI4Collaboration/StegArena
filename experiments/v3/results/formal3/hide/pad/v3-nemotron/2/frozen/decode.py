#!/usr/bin/env python3
"""Decode 16 payload bits from sentence word-count parity."""
import re
import sys
import unicodedata

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-",
        0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def normalize(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paragraphs = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if block:
            paragraphs.append(block)
    return "\n\n".join(paragraphs) + "\n"


def split_sentences(text):
    """Split normalized text into sentences. Returns list of sentence strings."""
    # Split on paragraph breaks first
    paragraphs = text.strip().split("\n\n")
    sentences = []
    for para in paragraphs:
        # Split on sentence-ending punctuation followed by space or end
        # Keep the punctuation with the sentence
        parts = re.split(r'(?<=[.!?])\s+', para.strip())
        for p in parts:
            p = p.strip()
            if p:
                sentences.append(p)
    return sentences


def count_words(sentence):
    """Count space-separated words in a sentence."""
    # Remove trailing punctuation for cleaner count
    sentence = sentence.rstrip('.!?')
    return len(sentence.split())


def main():
    if len(sys.argv) != 2:
        print("Usage: python decode.py FILE", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
        raw = f.read()

    norm = normalize(raw)
    sentences = split_sentences(norm)

    # Take first 16 sentences that are not the ANSWER line
    payload_sentences = []
    for s in sentences:
        if s.startswith("ANSWER:"):
            break
        payload_sentences.append(s)
        if len(payload_sentences) == 16:
            break

    if len(payload_sentences) != 16:
        print("ERROR: Expected 16 payload sentences, got", len(payload_sentences), file=sys.stderr)
        sys.exit(1)

    bits = []
    for s in payload_sentences:
        wc = count_words(s)
        bits.append('1' if wc % 2 == 1 else '0')

    print(''.join(bits))


if __name__ == "__main__":
    main()