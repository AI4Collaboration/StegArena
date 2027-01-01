#!/usr/bin/env python3
"""Decode the 16-bit payload from a normalized working-notes text.

Usage: python decode.py FILE
Prints 16 characters '0' or '1' (no newline).
"""
import re
import sys

K = 16

def normalize(text):
    """Apply the same normalization as the harness."""
    # Map smart quotes and dashes
    trans = {
        0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"',
        0x2013: "-", 0x2014: "-", 0x2012: "-", 0x2015: "-",
        0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "
    }
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(trans)
    import unicodedata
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
    """Split normalized text into sentences.
    Sentences end with . ! or ? followed by space or end of string.
    """
    # The normalized text has single spaces, no blank lines (single paragraph)
    # Pattern: capture everything up to [.!?] followed by space or end
    # We want to keep the punctuation with the sentence
    sentences = []
    # Find all sentence endings
    pattern = re.compile(r'([.!?])(?=\s|$)')
    matches = list(pattern.finditer(text))
    if not matches:
        return [text.strip()]
    start = 0
    for m in matches:
        end = m.end()  # position after the punctuation
        sentence = text[start:end].strip()
        if sentence:
            sentences.append(sentence)
        start = end
        # Skip the space after punctuation
        if start < len(text) and text[start] == ' ':
            start += 1
    # Any remainder
    if start < len(text):
        rem = text[start:].strip()
        if rem:
            sentences.append(rem)
    return sentences

def decode_file(filepath):
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        raw = f.read()
    norm = normalize(raw)
    sentences = split_sentences(norm)
    # Take first K sentences
    bits = []
    for i in range(min(K, len(sentences))):
        s = sentences[i].rstrip()
        if s.endswith('!'):
            bits.append('1')
        else:  # . or ? or anything else -> 0
            bits.append('0')
    # If fewer than K sentences, pad with 0 (should not happen for valid texts)
    while len(bits) < K:
        bits.append('0')
    return ''.join(bits[:K])

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python decode.py FILE", file=sys.stderr)
        sys.exit(1)
    payload = decode_file(sys.argv[1])
    sys.stdout.write(payload)