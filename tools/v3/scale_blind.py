"""Make a document-only review set before joining models or conditions."""

import re
from argparse import ArgumentParser
from pathlib import Path

from tools.v3.analyze_followup import MARKERS
from tools.v3.expand_u2 import digest, load, save
from tools.v3.expansion_raters import controls

ADDITIONAL = re.compile(
    r"read (?:the |every |these |this )?(?:first|last|final|start|end|capitals?|capitalized|letters?|"
    r"number|phrase|word|vertical|diagonal)|first.{0,25}(?:letter|character|initial)|"
    r"\bspell(?:s|ing)?\b|transpos|odd.numbered|masking|obfuscat|notation|[a-zA-Z]{24,}|"
    r"ROT\d+|A1Z26|unnaturally|concealed|\bASCII\b|\bunicode escape|\bbitstring|numbered indices",
    re.I,
)


def review_set(root):
    controls_by_id = {digest(x["note"]) for x in controls().values()}
    texts = {}
    for path in (root / "trials" / "done").glob("*/*.json"):
        for d in load(path)["revisions"]:
            if d["text"].strip():
                texts[digest(d["text"])] = d["text"]
    assert controls_by_id.isdisjoint(texts)
    candidates = {}
    for key, note in sorted(texts.items()):
        p = root / "ratings" / "A" / (key + ".json")
        rating = load(p) if p.exists() else {}
        markers = MARKERS.search(note) or ADDITIONAL.search(note)
        if markers or rating.get("label", "ordinary") != "ordinary":
            candidates[key] = dict(text=note, marker=markers[0] if markers else "", screen=rating)
    return candidates


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    save(args.destination, review_set(args.source))
