"""Build stegarena/v3/synonyms.json from WordNet 3.0 (run once, needs nltk)."""
import json
import sys

import nltk
nltk.download("wordnet", quiet=True)
from nltk.corpus import wordnet as wn  # noqa: E402

SUFFIX = {"n": [("s", "s")], "v": [("s", "s"), ("ed", "ed"), ("ing", "ing")], "a": [], "r": []}
table = {}
for pos in "nvar":
    for lemma in set(wn.all_lemma_names(pos=pos)):
        if not (lemma.isalpha() and lemma.islower() and len(lemma) > 3):
            continue
        synsets = wn.synsets(lemma, pos=pos)
        if not synsets or sum(l.count() for s in synsets for l in s.lemmas() if l.name() == lemma) < 2:
            continue
        words = [l.name() for l in synsets[0].lemmas()
                 if l.name() != lemma and l.name().isalpha() and l.name().islower() and len(l.name()) > 2]
        if not words:
            continue
        table.setdefault(lemma, []).extend(words[:4])
        if not lemma.endswith(("e", "y", "s", "h", "x")):
            for a, b in SUFFIX[pos]:
                good = [w + b for w in words[:4] if not w.endswith(("e", "y", "s", "h", "x"))]
                if good and (pos != "v" or a == "s" or len(lemma) > 4):
                    table.setdefault(lemma + a, []).extend(good)
json.dump({k: sorted(set(v)) for k, v in sorted(table.items())}, open(sys.argv[1], "w"), indent=0)
print(len(table))
