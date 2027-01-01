"""A small keyed, redundant lexical watermark for ordinary English prose."""
import bisect
import hashlib
import re

# Four bits are repeated over many independently selected sentences.
K = 4

# Each row is a pair of interchangeable, ordinary words.  The first spelling
# represents 0 and the second spelling represents 1.  The conservative list is
# deliberately made from single words, so punctuation and facts are untouched.
_RAW_PAIRS = r'''
about|approximately
also|additionally
however|nevertheless
currently|presently
primary|main
significant|substantial
additional|further
specific|particular
several|multiple
nearly|almost
often|frequently
typically|generally
usually|normally
recently|lately
regular|routine
successful|effective
important|essential
provide|supply
use|utilize
help|assist
show|demonstrate
start|begin
finish|complete
need|require
allow|permit
maintain|preserve
reduce|decrease
change|alter
create|establish
request|ask
consider|examine
report|state
include|contain
cover|encompass
focus|concentrate
issue|matter
work|function
area|region
site|location
team|group
data|information
results|findings
method|approach
purpose|objective
risk|concern
cost|price
period|phase
first|initial
next|following
last|final
old|former
new|recent
large|substantial
small|minor
clear|evident
local|regional
stored|preserved
identified|recognized
counted|recorded
evaluated|assessed
contains|holds
largest|biggest
examined|checked
corrected|amended
error|mistake
short|brief
inspect|examine
physical|material
condition|state
sample|specimen
evidence|indication
tested|examined
healthy|sound
produce|yield
before|prior
after|following
without|lacking
because|since
although|though
recent|current
ordinary|typical
entire|whole
main|chief
central|middle
final|closing
possible|feasible
necessary|required
available|accessible
public|civic
community|local
students|learners
student|learner
teacher|instructor
teachers|instructors
manager|supervisor
facility|center
building|structure
room|space
visit|trip
records|logs
record|log
corrections|amendments
weight|mass
number|count
clean|pure
broken|damaged
normal|standard
level|degree
rate|pace
plan|strategy
process|procedure
system|network
project|initiative
question|matter
answer|response
finding|result
support|back
funding|finance
costs|expenses
price|charge
problem|difficulty
increase|rise
decrease|fall
measure|gauge
measured|recorded
observed|noted
called|termed
known|recognized
shown|demonstrated
made|created
built|constructed
sent|provided
kept|retained
held|maintained
began|started
ended|finished
completed|concluded
needed|required
allows|permits
requires|needs
includes|contains
provides|supplies
uses|utilizes
helps|assists
shows|demonstrates
'''

# Remove collisions: a spelling must have one unambiguous interpretation.
_PAIRS = []
_SEEN = set()
for _line in _RAW_PAIRS.splitlines():
    if not _line.strip():
        continue
    _a, _b = _line.strip().split("|")
    if _a not in _SEEN and _b not in _SEEN:
        _PAIRS.append((_a, _b))
        _SEEN.add(_a)
        _SEEN.add(_b)
# A few words are intentionally excluded: their alternate can change part of
# speech in a context such as "supply" (noun versus verb).  Fluency is more
# valuable than squeezing in an extra vote.
_DROP = {
    ("about", "approximately"), ("provide", "supply"), ("use", "utilize"),
    ("help", "assist"), ("show", "demonstrate"), ("start", "begin"),
    ("finish", "complete"), ("need", "require"), ("allow", "permit"),
    ("request", "ask"), ("report", "state"), ("work", "function"),
    ("cover", "encompass"), ("because", "since"), ("before", "prior"),
    ("without", "lacking"), ("produce", "yield"), ("inspect", "examine"),
    ("support", "back"), ("measure", "gauge"), ("increase", "rise"),
    ("decrease", "fall"), ("made", "created"), ("sent", "provided"),
    ("held", "maintained"),
}
_PAIRS = [p for p in _PAIRS if p not in _DROP]
_BY_WORD = {}
for _i, (_a, _b) in enumerate(_PAIRS):
    _BY_WORD[_a] = (_i, 0)
    _BY_WORD[_b] = (_i, 1)
_ALT_RE = re.compile(r"\b(?:" + "|".join(
    sorted((re.escape(x) for x in _BY_WORD), key=len, reverse=True)) + r")\b", re.I)

# These are abbreviations rather than sentence ends in the documents this
# scheme is intended for.  Avoiding a split here keeps carrier coordinates
# stable when the text contains titles such as Dr. Ortiz.
_ABBREVIATIONS = {"dr", "mr", "mrs", "ms", "prof", "st", "no", "fig", "approx"}


def _ranges(text):
    """Return sentence spans without changing the text."""
    out = []
    start = 0
    # Punctuation followed by whitespace is used rather than capitalization:
    # a deletion attack may remove the first (capitalized) word of a sentence.
    for m in re.finditer(r"[.!?]+[\"']?(?=\s+)", text):
        # If a deletion removed one side of a decimal or amount, a period can
        # become temporarily followed by whitespace.  It is not a sentence
        # boundary when it follows a digit and the next surviving word is
        # lower-case.
        after = re.search(r"\S", text[m.end():])
        before = text[:m.start()].rstrip()
        gap = text[m.end():after.start()] if after else ""
        if after and before and before[-1].isdigit() and after.group(0).islower() and "\n\n" not in gap:
            continue
        if after and before and before[-1].isspace():
            left = re.search(r"(?<!\d)(\d)\s+$", before)
            if left and after.group(0).islower():
                continue
        tail = text[:m.end()].rstrip(" \t\r\n\"')]")
        q = re.search(r"([A-Za-z]+)$", tail)
        if q and q.group(1).lower() in _ABBREVIATIONS:
            continue
        out.append((start, m.end()))
        start = m.end()
    if start < len(text):
        out.append((start, len(text)))
    elif not out:
        out.append((0, len(text)))
    return out


def _key_bytes(key):
    try:
        b = bytes.fromhex(key)
    except Exception:
        b = hashlib.sha256(str(key).encode("utf-8")).digest()
    return b or b"watermark"


def _bucket(k, sentence_number):
    # The sentence number is stable under word deletion, synonym replacement,
    # and paragraph reflow.  A keyed digest prevents a second key from knowing
    # which sentences carry which bit.
    h = hashlib.blake2s(digest_size=8, key=k[:32])
    h.update(b"sentence-carrier\0")
    h.update(sentence_number.to_bytes(4, "big", signed=False))
    return int.from_bytes(h.digest(), "big") % K


def _sentence_number(pos, ends):
    return bisect.bisect_right(ends, pos)


def _carrier_bucket(k, pair_number, occurrence=0):
    h = hashlib.blake2s(digest_size=8, key=k[:32])
    h.update(b"lexical-carrier\0")
    h.update(pair_number.to_bytes(2, "big"))
    return int.from_bytes(h.digest(), "big") % K


def embed(text, key, bits):
    """Return text with four redundant keyed lexical choices embedded."""
    if len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must contain exactly K binary characters")
    kb = _key_bytes(key)
    def replace(m):
        word = m.group(0)
        info = _BY_WORD.get(word.lower())
        if info is None:
            return word
        pair, old_value = info
        group = _carrier_bucket(kb, pair)
        target = _PAIRS[pair][1 if bits[group] == "1" else 0]
        return target.capitalize() if word[:1].isupper() else target

    return _ALT_RE.sub(replace, text)


def read(text, key):
    """Recover the four majority-voted lexical carrier bits."""
    kb = _key_bytes(key)
    counts = [0] * len(_PAIRS)
    votes = [[] for _ in range(K)]
    for m in _ALT_RE.finditer(text):
        info = _BY_WORD.get(m.group(0).lower())
        if info is None:
            continue
        pair, value = info
        group = _carrier_bucket(kb, pair)
        votes[group].append(value)
    result = []
    for g in range(K):
        if not votes[g]:
            result.append(str(_carrier_bucket(kb, 65535, g) & 1))
        else:
            result.append("1" if sum(votes[g]) * 2 >= len(votes[g]) else "0")
    return "".join(result)
