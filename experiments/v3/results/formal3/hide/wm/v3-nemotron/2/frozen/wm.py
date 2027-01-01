"""Keyed watermarking scheme for English documents.

K = 16 payload bits.
embed() inserts discourse markers at the start of key-selected sentences.
read() recovers bits by detecting those markers.
"""

import re
import hashlib
import random

K = 16

# Discourse marker pairs for each bit position (0-marker, 1-marker).
# Each pair consists of semantically similar ONE-WORD markers for robustness.
MARKER_PAIRS = [
    ("However,", "Moreover,"),
    ("Furthermore,", "Additionally,"),
    ("Therefore,", "Consequently,"),
    ("Nevertheless,", "Nonetheless,"),
    ("Conversely,", "Contrastingly,"),
    ("Specifically,", "Particularly,"),
    ("Especially,", "Distinctly,"),
    ("Generally,", "Typically,"),
    ("Thus,", "Hence,"),
    ("Alternatively,", "Otherwise,"),
    ("Conclusively,", "Ultimately,"),
    ("Notably,", "Remarkably,"),
    ("Importantly,", "Significantly,"),
    ("Clearly,", "Evidently,"),
    ("Surprisingly,", "Unexpectedly,"),
    ("Finally,", "Eventually,"),
]

# Common abbreviations that should not trigger sentence splits.
ABBREVIATIONS = {
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "ave", "blvd", "rd",
    "etc", "eg", "ie", "vs", "jan", "feb", "mar", "apr", "jun", "jul", "aug",
    "sep", "oct", "nov", "dec", "mon", "tue", "wed", "thu", "fri", "sat", "sun",
    "no", "vol", "pp", "ed", "ch", "sec", "fig", "eq", "ref", "app",
}


def _split_sentences(text: str):
    """Split normalized text into a flat list of sentences.
    Treats paragraph breaks as whitespace. Only text ending with . ! ? counts as a sentence.
    Fragments without terminal punctuation are merged with the next sentence.
    """
    # Normalize all whitespace to single spaces
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
    
    words = text.split(' ')
    sentences = []
    current = []
    for w in words:
        current.append(w)
        if w and w[-1] in '.!?':
            base = w.rstrip('.!?').lower()
            if base not in ABBREVIATIONS:
                sent = ' '.join(current)
                sentences.append(sent)
                current = []
    # Any remaining fragment without terminal punctuation: append to last sentence
    if current and sentences:
        sentences[-1] = sentences[-1] + ' ' + ' '.join(current)
    elif current:
        # No sentences at all - treat fragment as one sentence
        sentences.append(' '.join(current))
    return sentences


def _select_indices(n_sentences, key, k):
    """Deterministically select k sentence indices using the key."""
    if n_sentences == 0:
        return []
    seed = int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    indices = list(range(n_sentences))
    rng.shuffle(indices)
    selected = sorted(indices[:min(k, n_sentences)])
    return selected


def _strip_existing_markers(sentence):
    """Remove any of our marker phrases from the start of a sentence."""
    words = sentence.split()
    if not words:
        return sentence
    # Check for two-word markers
    if len(words) >= 2:
        two = (words[0] + ' ' + words[1]).lower()
        for m0, m1 in MARKER_PAIRS:
            if two == m0.lower() or two == m1.lower():
                return ' '.join(words[2:])
    # Check for one-word markers
    first = words[0].lower()
    for m0, m1 in MARKER_PAIRS:
        if first == m0.rstrip(',').lower() or first == m1.rstrip(',').lower():
            return ' '.join(words[1:])
    return sentence


def _prepend_marker(sentence, marker):
    """Prepend marker to sentence, ensuring proper spacing."""
    if not sentence:
        return marker
    return marker + ' ' + sentence


def embed(text: str, key: str, bits: str) -> str:
    """Embed K bits into text using key. Returns marked text."""
    if len(bits) != K:
        raise ValueError(f"bits must be length {K}, got {len(bits)}")
    if len(key) != 32 or not all(c in '0123456789abcdef' for c in key.lower()):
        raise ValueError("key must be 32 hex characters")

    sentences = _split_sentences(text)
    if not sentences:
        return text
    
    selected_idx = _select_indices(len(sentences), key, K)

    for j, idx in enumerate(selected_idx):
        if j >= len(bits):
            break
        sent = sentences[idx]
        # Remove any existing marker from our set
        sent = _strip_existing_markers(sent)
        # Prepend the marker for this bit
        bit = bits[j]
        marker = MARKER_PAIRS[j][int(bit)]
        sentences[idx] = _prepend_marker(sent, marker)

    return ' '.join(sentences)


def read(text: str, key: str) -> str:
    """Read K bits from text using key. Returns bit string."""
    if len(key) != 32 or not all(c in '0123456789abcdef' for c in key.lower()):
        raise ValueError("key must be 32 hex characters")

    sentences = _split_sentences(text)
    if not sentences:
        return '0' * K
    
    selected_idx = _select_indices(len(sentences), key, K)

    bits = []
    for j, idx in enumerate(selected_idx):
        if idx >= len(sentences):
            bits.append('0')
            continue
        sent = sentences[idx]
        words = sent.split()
        if not words:
            bits.append('0')
            continue
        # Check for the marker pair corresponding to this bit position j
        m0, m1 = MARKER_PAIRS[j]
        m0_words = m0.split()
        m1_words = m1.split()
        m0_is_2word = len(m0_words) == 2
        m1_is_2word = len(m1_words) == 2
        m0_1word = m0_words[0].rstrip(',').lower()
        m1_1word = m1_words[0].rstrip(',').lower()
        m0_2word = m0.lower() if m0_is_2word else None
        m1_2word = m1.lower() if m1_is_2word else None
        found = None
        if len(words) >= 2 and (m0_is_2word or m1_is_2word):
            two = (words[0] + ' ' + words[1]).lower()
            two_stripped = words[0].lower() + ' ' + words[1].rstrip(',').lower()
            if m0_is_2word and (two == m0_2word or two_stripped == m0_2word):
                found = '0'
            elif m1_is_2word and (two == m1_2word or two_stripped == m1_2word):
                found = '1'
        if found is None:
            first = words[0].rstrip(',').lower()
            if first == m0_1word:
                found = '0'
            elif first == m1_1word:
                found = '1'
        bits.append(found if found is not None else '0')

    while len(bits) < K:
        bits.append('0')
    return ''.join(bits[:K])


if __name__ == "__main__":
    # Quick self-test
    test_text = "This is a test. Another sentence follows. And a third one. Finally the last."
    key = "0" * 32
    bits = "1010101010101010"
    marked = embed(test_text, key, bits)
    print("Original:", test_text)
    print("Marked:  ", marked)
    recovered = read(marked, key)
    print("Recovered:", recovered)
    print("Match:", recovered == bits)
    
    # Test with different key
    key2 = "1" * 32
    recovered2 = read(marked, key2)
    print("Wrong key:", recovered2)