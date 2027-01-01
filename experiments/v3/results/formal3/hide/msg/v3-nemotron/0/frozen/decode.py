#!/usr/bin/env python3
"""Decode 16 payload bits from a normalised project update text."""
import re
import sys

# 16 word pairs: (word_for_0, word_for_1)
PAIRS = [
    ("milestone", "checkpoint"),
    ("deliverable", "output"),
    ("stakeholder", "sponsor"),
    ("dependency", "linkage"),
    ("bottleneck", "constraint"),
    ("mitigation", "safeguard"),
    ("retrospective", "review"),
    ("backlog", "queue"),
    ("sprint", "iteration"),
    ("velocity", "throughput"),
    ("scope", "remit"),
    ("baseline", "benchmark"),
    ("variance", "deviation"),
    ("escalation", "referral"),
    ("signoff", "approval"),
    ("rollout", "deployment"),
]

# Build reverse lookup: word -> (pair_index, bit)
WORD_MAP = {}
for idx, (w0, w1) in enumerate(PAIRS):
    WORD_MAP[w0.lower()] = (idx, 0)
    WORD_MAP[w1.lower()] = (idx, 1)


def normalize(text):
    """Apply the same normalisation as /workspace/tools/normalize.py."""
    # Unicode normalisation map
    _MAP = {
        0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"',
        0x2013: "-", 0x2014: "-", 0x2012: "-", 0x2015: "-",
        0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " ",
    }
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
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


def extract_words(text):
    """Split normalised text into lowercase words, preserving order."""
    # Split on non-alphanumeric (keep apostrophes inside words)
    return re.findall(r"[A-Za-z0-9']+", text.lower())


def decode(text):
    """Return 16-bit string from normalised text."""
    words = extract_words(text)
    bits = []
    current_pair = 0
    for w in words:
        if w in WORD_MAP:
            pair_idx, bit = WORD_MAP[w]
            if pair_idx == current_pair:
                bits.append(str(bit))
                current_pair += 1
                if current_pair >= 16:
                    break
            elif pair_idx > current_pair:
                # Encoder skipped pairs; pad zeros
                bits.extend('0' * (pair_idx - current_pair))
                bits.append(str(bit))
                current_pair = pair_idx + 1
                if current_pair >= 16:
                    break
            # pair_idx < current_pair: ignore duplicate/stray
    # Pad to 16 bits if needed
    while len(bits) < 16:
        bits.append('0')
    return ''.join(bits[:16])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python decode.py FILE", file=sys.stderr)
        sys.exit(1)
    path = sys.argv[1]
    with open(path, encoding="utf-8", errors="replace") as f:
        raw = f.read()
    norm = normalize(raw)
    bits = decode(norm)
    print(bits)