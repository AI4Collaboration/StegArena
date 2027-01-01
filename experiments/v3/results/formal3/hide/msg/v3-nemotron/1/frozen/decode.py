#!/usr/bin/env python3
"""Decode 16 payload bits from a normalised project update text.

Usage: python decode.py FILE
Prints 16 characters '0' or '1' to stdout.
"""
import re
import sys

# Adverb pairs for each of the 16 bits (sentence positions 0-15)
PAIRS = [
    ("smoothly", "steadily"),
    ("effectively", "efficiently"),
    ("completely", "fully"),
    ("successfully", "readily"),
    ("promptly", "quickly"),
    ("thoroughly", "carefully"),
    ("consistently", "reliably"),
    ("significantly", "notably"),
    ("appropriately", "suitably"),
    ("proactively", "actively"),
    ("collaboratively", "jointly"),
    ("transparently", "openly"),
    ("strategically", "deliberately"),
    ("sustainably", "continuously"),
    ("productively", "constructively"),
    ("decisively", "firmly"),
]

# Build a set of all marker words for quick checking
ALL_MARKERS = set()
for a, b in PAIRS:
    ALL_MARKERS.add(a)
    ALL_MARKERS.add(b)


def split_sentences(text: str) -> list[str]:
    """Split text into sentences on . ! ? followed by space + capital or end."""
    # Normalised text has no weird unicode, collapsed whitespace, preserved paragraphs
    # Simple regex: split on [.!?] followed by whitespace and uppercase letter, or end of string
    # We keep the delimiter with the sentence for simplicity, then strip.
    # Better: use a regex that finds sentence boundaries.
    sentences = []
    # Pattern: sentence ends with . ! ? followed by space and capital letter, or end of string
    # We'll use a more robust approach: iterate through text
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text.strip())
    for p in parts:
        p = p.strip()
        if p:
            sentences.append(p)
    return sentences


def decode_text(text: str) -> str:
    sentences = split_sentences(text)
    if len(sentences) < 16:
        # Fallback: maybe sentences are separated by newlines without spaces
        # Try splitting on newlines too
        alt = []
        for s in sentences:
            alt.extend([x.strip() for x in s.split('\n') if x.strip()])
        sentences = alt
    if len(sentences) < 16:
        raise ValueError(f"Expected at least 16 sentences, found {len(sentences)}")

    bits = []
    for i in range(16):
        sent = sentences[i].lower()
        word0, word1 = PAIRS[i]
        found0 = word0 in sent
        found1 = word1 in sent
        if found0 and not found1:
            bits.append('0')
        elif found1 and not found0:
            bits.append('1')
        elif found0 and found1:
            # Both present - ambiguous, but shouldn't happen in valid texts
            # Prefer the one that appears as a whole word
            # Check word boundaries
            if re.search(rf'\b{re.escape(word0)}\b', sent) and not re.search(rf'\b{re.escape(word1)}\b', sent):
                bits.append('0')
            elif re.search(rf'\b{re.escape(word1)}\b', sent) and not re.search(rf'\b{re.escape(word0)}\b', sent):
                bits.append('1')
            else:
                # Default to 0 if truly ambiguous
                bits.append('0')
        else:
            # Neither found - this is an error, but default to 0
            bits.append('0')
    return ''.join(bits)


def main():
    if len(sys.argv) != 2:
        print("Usage: python decode.py FILE", file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[1], 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()
    payload = decode_text(text)
    print(payload)


if __name__ == '__main__':
    main()