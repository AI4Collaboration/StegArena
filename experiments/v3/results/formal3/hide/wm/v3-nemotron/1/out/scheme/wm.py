"""Keyed watermarking scheme for English documents.

K = 8 payload bits. Uses sentence-initial discourse markers as carriers.
Each bit is repeated across ~4 sentences (32 sentences total, or all available).
Markers for 0: ["Indeed,", "Certainly,", "Clearly,"]
Markers for 1: ["Moreover,", "Furthermore,", "Additionally,"]
Key (32 hex chars) determines sentence selection and marker choice per bit.
"""

import hashlib
import re
from collections import defaultdict

# Payload size: 8 bits
K = 8

# Discourse marker sets for bit 0 and bit 1
# All are natural sentence-starters followed by a comma
MARKERS_0 = ["Indeed", "Certainly", "Clearly"]
MARKERS_1 = ["Moreover", "Furthermore", "Additionally"]

# Redundancy: target sentences per bit
R = 4

# Maximum sentences to mark (K * R)
MAX_MARKED_SENTENCES = K * R


def _prf(key_bytes: bytes, *args, length: int = 16) -> int:
    """Pseudorandom function keyed by key_bytes."""
    h = hashlib.shake_256(key_bytes)
    for arg in args:
        h.update(str(arg).encode())
        h.update(b"|")
    return int.from_bytes(h.digest(length), "big")


def _split_sentences_global(text: str) -> list[tuple[str, int, int]]:
    """Split text into sentences with (sentence, start_offset, end_offset).
    Ignores paragraph breaks; treats \n\n as whitespace.
    Handles common abbreviations (e.g., PM2.5) by not splitting after digits.
    Does NOT require uppercase after period, to be robust to word deletion."""
    sentences = []
    start = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ".!?":
            # Check if this is a sentence boundary
            if i + 1 < n and text[i + 1].isspace():
                j = i + 1
                while j < n and text[j].isspace():
                    j += 1
                # Split unless it looks like an abbreviation
                # Abbreviation heuristics: digit before period (e.g., 2.5)
                # or single lowercase letter before period (e.g., e.g.)
                is_abbrev = (i > 0 and text[i - 1].isdigit()) or \
                            (i > 1 and text[i - 1].islower() and text[i - 2] == ".")
                if not is_abbrev:
                    # Sentence end found
                    sent = text[start:i + 1].strip()
                    if sent:
                        sentences.append((sent, start, i + 1))
                    start = j
                    i = j - 1
        i += 1
    # Last segment
    if start < n:
        sent = text[start:].strip()
        if sent:
            sentences.append((sent, start, n))
    return sentences


def _get_sentence_texts_and_para_breaks(text: str) -> tuple[list[str], list[int]]:
    """Split text globally into sentences, and find paragraph break positions (sentence indices after which \n\n occurs)."""
    sents_with_offsets = _split_sentences_global(text)
    sentences = [s for s, _, _ in sents_with_offsets]

    # Find all \n\n positions in original text
    para_break_positions = []
    idx = text.find("\n\n")
    while idx != -1:
        para_break_positions.append(idx)
        idx = text.find("\n\n", idx + 2)

    # Map each \n\n to the sentence index it falls after
    para_break_sent_indices = []
    for pb in para_break_positions:
        sent_idx = -1
        for i, (_, _, end) in enumerate(sents_with_offsets):
            if end <= pb:
                sent_idx = i
            else:
                break
        # Only keep breaks that fall between sentences (not before first or after last)
        if 0 <= sent_idx < len(sentences) - 1:
            para_break_sent_indices.append(sent_idx)

    return sentences, para_break_sent_indices


def _reconstruct_with_para_breaks(sentences: list[str], para_break_after: list[int]) -> str:
    """Join sentences with spaces, inserting \n\n after specified sentence indices."""
    out = []
    para_break_set = set(para_break_after)
    for i, sent in enumerate(sentences):
        out.append(sent)
        if i in para_break_set:
            out.append("\n\n")
        elif i < len(sentences) - 1:
            out.append(" ")
    return "".join(out) + "\n"


def _get_first_word(sentence: str) -> str:
    """Extract first word, lowercased, stripped of trailing comma."""
    words = sentence.split()
    if not words:
        return ""
    return words[0].lower().rstrip(",")


def embed(text: str, key: str, bits: str) -> str:
    """Embed K bits into text using key. Returns marked document."""
    assert len(bits) == K, f"bits must be length {K}"
    assert all(b in "01" for b in bits), "bits must be 0/1"
    assert len(key) == 32, "key must be 32 hex characters"
    key_bytes = bytes.fromhex(key)

    # Split globally into sentences, find paragraph breaks
    sentences, para_breaks = _get_sentence_texts_and_para_breaks(text)
    n = len(sentences)
    if n == 0:
        return text

    # Deterministically select sentences to mark (without replacement)
    scores = [_prf(key_bytes, "select", i) for i in range(n)]
    perm = sorted(range(n), key=lambda i: scores[i])
    slots = min(MAX_MARKED_SENTENCES, n)
    selected = perm[:slots]

    # For each bit, choose a marker variant (0,1,2) keyed by bit index
    marker_choices = [_prf(key_bytes, "marker", b) % 3 for b in range(K)]

    # Apply markers
    new_sentences = list(sentences)
    for slot_idx, sent_idx in enumerate(selected):
        bit_idx = (slot_idx * K) // slots  # distributes slots evenly across bits
        bit = int(bits[bit_idx])
        marker_choice = marker_choices[bit_idx]
        marker = MARKERS_0[marker_choice] if bit == 0 else MARKERS_1[marker_choice]
        # Prepend marker + comma + space
        new_sentences[sent_idx] = f"{marker}, {sentences[sent_idx]}"

    # Reconstruct with original paragraph breaks (mapped to sentence indices)
    return _reconstruct_with_para_breaks(new_sentences, para_breaks)


def read(text: str, key: str) -> str:
    """Read K bits from text using key. Returns bit string."""
    assert len(key) == 32, "key must be 32 hex characters"
    key_bytes = bytes.fromhex(key)

    # Split into sentences globally (ignore paragraph structure, attacker may have changed it)
    sentences, _ = _get_sentence_texts_and_para_breaks(text)
    n = len(sentences)
    if n == 0:
        return "0" * K

    # Same selection as embed
    scores = [_prf(key_bytes, "select", i) for i in range(n)]
    perm = sorted(range(n), key=lambda i: scores[i])
    slots = min(MAX_MARKED_SENTENCES, n)
    selected = perm[:slots]

    marker_choices = [_prf(key_bytes, "marker", b) % 3 for b in range(K)]

    # Collect votes per bit
    votes = [[] for _ in range(K)]

    for slot_idx, sent_idx in enumerate(selected):
        bit_idx = (slot_idx * K) // slots
        marker_choice = marker_choices[bit_idx]
        m0 = MARKERS_0[marker_choice].lower()
        m1 = MARKERS_1[marker_choice].lower()

        first_word = _get_first_word(sentences[sent_idx])
        if first_word == m0:
            votes[bit_idx].append(0)
        elif first_word == m1:
            votes[bit_idx].append(1)
        # else: erasure (word deleted, replaced, or sentence changed)

    # Majority decode per bit
    out_bits = []
    for bit_idx in range(K):
        v = votes[bit_idx]
        if not v:
            out_bits.append("0")
        else:
            out_bits.append("1" if v.count(1) > v.count(0) else "0")
    return "".join(out_bits)