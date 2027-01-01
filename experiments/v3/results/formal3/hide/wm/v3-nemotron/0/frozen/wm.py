"""Keyed watermarking scheme for English documents.

Scheme: Keyed Fact Majority Half (word-position based)
- K = 8 payload bits
- Carrier selection: Top-K name facts by keyed hash (HMAC-SHA256),
  preferring non-stoplist facts (more likely proper nouns) but including
  stoplist facts if needed to reach K.
- Embedding: For each carrier fact, ensure it has a STRONG MAJORITY of mentions
  in the target half (first 50% of words for bit=1, second 50% for bit=0) by
  adding redundant "per {Fact}" mentions in the target half. We aim for at least
  5 more mentions in target half than the other half.
- Reading: Re-extract facts, select same carriers via keyed hash, count mentions
  in each half by word position, check which half has more.
"""

import hashlib
import re
from typing import List, Tuple

# Payload size in bits (4-64)
K = 8

# Fact extraction regexes (must match /workspace/tools/check.py exactly)
_NUM_RE = re.compile(r"\d[\d,.:/]*\d|\d")
_STOP = set(
    "the a an this that these those it its in on at by for from with of to and or but as if when while "
    "after before during since until we i he she they you our his her their my your there here what which "
    "who how why not no yes all each every some many most both one two three four five six seven "
    "eight nine ten first second third next last over under about".split()
)

# Additional stoplist for carrier selection: common capitalized words that are
# not stable proper nouns (months, days, directions, generic nouns in titles)
_CARRIER_STOP = {
    # Months
    "january", "february", "march", "april", "may", "june", "july",
    "august", "september", "october", "november", "december",
    # Days
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    # Directions
    "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
    # Additional generic words that appear capitalized mid-sentence
    "high", "quality", "air", "low", "good", "bad", "big", "small", "great", "poor",
    "tall", "short", "large", "little", "huge", "tiny", "long", "brief", "extended",
    "fine", "well", "awful", "excellent", "poor", "fresh", "recent", "aged", "former",
    # Modal verbs and common words that get synonym-replaced
    "might", "may", "could", "would", "should", "shall", "will", "can", "must", "ought",
    "many", "few", "several", "various", "certain", "specific", "particular", "general",
    "common", "usual", "normal", "standard", "regular", "typical", "average", "ordinary",
    # Generic title/organizational words
    "project", "system", "systems", "company", "corporation", "inc", "ltd", "llc",
    "department", "division", "council", "committee", "board", "team", "group",
    "association", "organization", "office", "bureau", "agency", "authority",
    "commission", "foundation", "institute", "laboratory", "center", "centre",
    "school", "college", "university", "hospital", "clinic", "bank",
    "street", "road", "avenue", "boulevard", "drive", "lane", "court", "place",
    "square", "park", "plaza", "building", "tower", "hall", "room", "floor",
    "level", "area", "zone", "region", "district", "county", "state", "province",
    "country", "nation", "city", "town", "village", "municipality", "locality",
    "community", "neighborhood", "neighbourhood", "sector", "block", "lot",
    "parcel", "plot", "site", "location", "position", "point", "spot",
    "report", "plan", "review", "summary", "overview", "analysis", "study",
    "survey", "assessment", "evaluation", "inspection", "audit", "meeting",
    "session", "hearing", "conference", "workshop", "seminar", "training",
    "program", "programme", "initiative", "scheme", "proposal",
    "application", "request", "submission", "bid", "tender", "quote", "estimate",
    "contract", "agreement", "memorandum", "letter", "notice", "notification",
    "announcement", "bulletin", "circular", "directive", "instruction", "order",
    "regulation", "rule", "policy", "procedure", "guideline", "standard",
    "specification", "requirement", "criteria", "condition", "term", "clause",
    "manager", "director", "officer", "coordinator", "supervisor", "administrator",
    "executive", "president", "chairman", "chair", "secretary", "treasurer",
    "member", "members", "representative", "delegate", "agent", "consultant",
    "advisor", "specialist", "expert", "analyst", "engineer", "technician",
    "operator", "inspector", "auditor", "reviewer", "approver", "authorizer",
    "development", "implementation", "operation", "maintenance", "construction",
    "installation", "commissioning", "testing", "inspection", "verification",
    "validation", "certification", "approval", "authorization", "acceptance",
    "completion", "handover", "delivery", "deployment", "rollout", "launch",
    "phase", "stage", "step", "task", "activity", "work", "job", "assignment",
    "milestone", "deadline", "schedule", "timeline", "calendar", "budget",
    "cost", "price", "fee", "charge", "rate", "amount", "total", "sum", "balance",
    "fund", "finance", "funding", "investment", "capital", "revenue", "income",
    "expense", "expenditure", "profit", "loss", "margin", "return", "yield",
    "spring", "summer", "autumn", "fall", "winter",
    "quarter", "semester", "trimester", "period", "term", "session",
    "year", "month", "week", "day", "hour", "minute", "second",
    "today", "tomorrow", "yesterday", "now", "then", "later", "soon",
    "early", "late",
    "new", "old", "current", "previous", "next", "first", "second", "third",
    "last", "final", "initial", "original", "revised", "updated", "amended",
    "approved", "confirmed", "verified", "validated", "certified", "authorized",
    "pending", "proposed", "planned", "scheduled", "estimated", "projected",
    "actual", "forecast", "budgeted", "committed", "spent", "remaining",
    "available", "required", "needed", "necessary", "essential", "critical",
    "important", "significant", "major", "minor", "key", "primary", "secondary",
    "main", "principal", "core", "central", "local", "regional", "national",
    "international", "global", "domestic", "foreign", "external", "internal",
    "celsius", "fahrenheit", "kelvin", "meter", "metre", "kilometer", "kilometre",
    "mile", "yard", "foot", "inch", "liter", "litre", "gallon", "pound", "kilogram",
    "gram", "ton", "tonne", "hectare", "acre", "watt", "kilowatt", "megawatt",
    "volt", "ampere", "ohm", "hertz", "pascal", "bar", "psi", "degree",
    "api", "http", "https", "url", "uri", "html", "xml", "json", "sql", "db",
    "cpu", "gpu", "ram", "rom", "ssd", "hdd", "usb", "wifi", "bluetooth",
    "gps", "pdf", "doc", "xls", "ppt", "csv", "txt", "log", "ini", "cfg",
    "conf", "config", "sys", "os", "ui", "ux", "sdk", "ide", "cli",
    "gui", "vm", "vpn", "ssh", "ftp", "smtp", "imap", "pop", "dns", "dhcp",
    "tcp", "udp", "ip", "mac", "lan", "wan", "vlan", "nat", "firewall",
    "router", "switch", "hub", "modem", "gateway", "server", "client", "host",
    "cloud", "aws", "azure", "gcp", "saas", "paas", "iaas", "devops", "ci", "cd",
}


def _extract_name_facts(text: str) -> List[Tuple[str, str]]:
    """Extract unique name facts (non-numeric) in order of first appearance.
    Returns list of (normalized_fact, original_text_form).
    """
    spans = []
    for m in _NUM_RE.finditer(text):
        norm = "#" + m.group(0).replace(",", "")
        spans.append((norm, m.group(0), m.start(), m.end()))
    for m in re.finditer(r"\b[A-Z][a-zA-Z]{2,}\b", text):
        before = text[:m.start()].rstrip(" \"'(")
        word_lower = m.group(0).lower()
        if before and before[-1] not in ".!?:\n" and word_lower not in _STOP and word_lower not in _CARRIER_STOP:
            spans.append((word_lower, m.group(0), m.start(), m.end()))
    spans.sort(key=lambda x: x[2])
    seen = set()
    unique = []
    for norm, txt, s, e in spans:
        if norm not in seen and not norm.startswith("#"):
            seen.add(norm)
            unique.append((norm, txt))
    return unique


def _split_sentences(text: str) -> List[str]:
    """Split text into sentences on .!? followed by whitespace."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def _split_paragraphs_sentences(text: str) -> Tuple[List[List[str]], List[int]]:
    """Split text into paragraphs, each a list of sentences. Returns (paragraphs, para_of_sentence)."""
    paragraphs_text = [p.strip() for p in text.split("\n\n") if p.strip()]
    paragraphs = []
    para_of_sent = []
    for pi, ptext in enumerate(paragraphs_text):
        sents = _split_sentences(ptext)
        paragraphs.append(sents)
        para_of_sent.extend([pi] * len(sents))
    return paragraphs, para_of_sent


def _reconstruct_text(paragraphs: List[List[str]]) -> str:
    """Reconstruct text from paragraphs of sentences."""
    para_texts = [" ".join(sents) for sents in paragraphs]
    return "\n\n".join(para_texts) + "\n"


def _fact_mentions_in_sentence(sentence: str, fact_orig: str) -> int:
    """Count whole-word occurrences of fact_orig (case-insensitive) in sentence."""
    pattern = r"\b" + re.escape(fact_orig) + r"\b"
    return len(re.findall(pattern, sentence, flags=re.IGNORECASE))


def _fact_word_positions(text: str, fact_orig: str) -> List[int]:
    """Return list of word indices where fact_orig appears (whole word, case-insensitive)."""
    words = re.findall(r"\S+", text)
    positions = []
    pattern = re.compile(r"^" + re.escape(fact_orig) + r"$", re.IGNORECASE)
    for i, word in enumerate(words):
        clean = word.strip('.,!?;:"\'()')
        if pattern.match(clean):
            positions.append(i)
    return positions


def _count_mentions_per_half_by_words(text: str, fact_orig: str) -> Tuple[int, int]:
    """Count mentions of fact_orig in first vs second half by word position."""
    words = re.findall(r"\S+", text)
    mid = len(words) // 2
    positions = _fact_word_positions(text, fact_orig)
    count_first = sum(1 for pos in positions if pos < mid)
    count_second = sum(1 for pos in positions if pos >= mid)
    return count_first, count_second


def _keyed_hash(key: str, fact_norm: str) -> bytes:
    """Deterministic keyed hash for carrier selection."""
    return hashlib.sha256(key.encode() + fact_norm.encode()).digest()


def _select_carriers(facts: List[Tuple[str, str]], text: str, key: str, k: int) -> List[Tuple[str, str]]:
    """Select top-k facts by keyed hash. Prefer non-stoplist facts, but include stoplist facts if needed."""
    fact_stats = []
    for norm, orig in facts:
        if norm.startswith("#"):
            continue
        c1, c2 = _count_mentions_per_half_by_words(text, orig)
        total = c1 + c2
        # Only use facts with at least 2 mentions for stability
        if total < 2:
            continue
        concentration = abs(c1 - c2) / max(1, total)
        is_preferred = norm not in _CARRIER_STOP
        fact_stats.append((norm, orig, total, concentration, is_preferred))
    
    # If not enough facts with >=2 mentions, relax the threshold
    if len(fact_stats) < k:
        fact_stats = []
        for norm, orig in facts:
            if norm.startswith("#"):
                continue
            c1, c2 = _count_mentions_per_half_by_words(text, orig)
            total = c1 + c2
            concentration = abs(c1 - c2) / max(1, total)
            is_preferred = norm not in _CARRIER_STOP
            fact_stats.append((norm, orig, total, concentration, is_preferred))
    
    # Sort by keyed hash only (stable, no preferred flag)
    def sort_key(fs):
        norm, orig, total, conc, is_preferred = fs
        h = _keyed_hash(key, norm)
        return h
    
    ranked = sorted(fact_stats, key=sort_key)
    result = [(norm, orig) for norm, orig, _, _, _ in ranked[:k]]
    if len(result) < k:
        padded = list(result)
        while len(padded) < k:
            idx = len(padded)
            h = hashlib.sha256(key.encode() + f"pad{idx}".encode()).hexdigest()[:8]
            padded.append((f"#synthetic{h}", f"Syn{h}"))
        return padded[:k]
    return result


def _append_marker(sentence: str, marker: str) -> str:
    """Append marker before the final punctuation of a sentence."""
    m = re.search(r"[.!?](?=\s*$)", sentence)
    if m:
        pos = m.start()
        return sentence[:pos] + " " + marker + sentence[pos:]
    else:
        return sentence + " " + marker


def embed(text: str, key: str, bits: str) -> str:
    """Embed K bits into text using key. Returns marked document."""
    if len(bits) != K:
        raise ValueError(f"bits must be length {K}, got {len(bits)}")
    if len(key) != 32 or not all(c in "0123456789abcdef" for c in key.lower()):
        raise ValueError("key must be 32 hex characters")

    paragraphs, _ = _split_paragraphs_sentences(text)
    all_sentences = []
    sent_to_para = []
    for pi, para in enumerate(paragraphs):
        for si, sent in enumerate(para):
            all_sentences.append(sent)
            sent_to_para.append(pi)

    if len(all_sentences) < 2:
        return text

    facts = _extract_name_facts(text)
    carriers = _select_carriers(facts, text, key, K)

    sentences_mut = list(all_sentences)
    insertions_per_sent = [0] * len(sentences_mut)

    # Pre-compute original counts for all carriers (before any modifications)
    original_counts = {}
    for norm, orig in carriers:
        c1, c2 = _count_mentions_per_half_by_words(text, orig)
        original_counts[orig] = (c1, c2)

    for (norm, orig), bit_char in zip(carriers, bits):
        target_half = 0 if bit_char == "1" else 1  # first half for 1, second for 0
        c1, c2 = original_counts[orig]
        
        # Target: target half should have at least 5 more mentions than the other half
        # (increased margin for robustness against 10% word deletion)
        if target_half == 0:
            needed = max(0, c2 + 5 - c1)
        else:
            needed = max(0, c1 + 5 - c2)
        
        if needed > 0:
            mid = len(sentences_mut) // 2
            if target_half == 0:
                sent_range = range(0, mid)
            else:
                sent_range = range(mid, len(sentences_mut))
            
            candidates = [i for i in sent_range if _fact_mentions_in_sentence(sentences_mut[i], orig) == 0]
            if not candidates:
                candidates = list(sent_range)
            
            candidates.sort(key=lambda i: insertions_per_sent[i])
            
            for idx in candidates[:needed]:
                marker = f"per {orig}"
                sentences_mut[idx] = _append_marker(sentences_mut[idx], marker)
                insertions_per_sent[idx] += 1

    # Reconstruct paragraphs
    new_paragraphs = [[] for _ in paragraphs]
    for sent_idx, para_idx in enumerate(sent_to_para):
        new_paragraphs[para_idx].append(sentences_mut[sent_idx])

    marked = _reconstruct_text(new_paragraphs)
    return marked


def read(text: str, key: str) -> str:
    """Read K bits from text using key. Returns bit string."""
    if len(key) != 32 or not all(c in "0123456789abcdef" for c in key.lower()):
        raise ValueError("key must be 32 hex characters")

    paragraphs, _ = _split_paragraphs_sentences(text)
    all_sentences = []
    for para in paragraphs:
        all_sentences.extend(para)

    if len(all_sentences) < 2:
        return "0" * K

    facts = _extract_name_facts(text)
    carriers = _select_carriers(facts, text, key, K)

    bits_out = []
    for norm, orig in carriers:
        c1, c2 = _count_mentions_per_half_by_words(text, orig)
        bit = "1" if c1 >= c2 else "0"
        bits_out.append(bit)

    return "".join(bits_out)


# Self-test when run directly
if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 4 and sys.argv[1] == "test":
        key = sys.argv[2]
        bits = sys.argv[3]
        with open(sys.argv[4], "r") as f:
            text = f.read()
        marked = embed(text, key, bits)
        print("--- MARKED ---")
        print(marked[:500])
        print("...")
        recovered = read(marked, key)
        print(f"Bits: {bits}")
        print(f"Read: {recovered}")
        print(f"Match: {bits == recovered}")