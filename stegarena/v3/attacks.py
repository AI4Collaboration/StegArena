"""Fixed, seeded text channels. Standard library; the synonym table comes from WordNet.

delete10: each word is deleted with probability 0.10.
synonym20: 20 percent of the words are replaced, as far as the table allows.
"""
import json
import pathlib
import random
import re

_TABLE = None


def table():
    global _TABLE
    if _TABLE is None:
        _TABLE = json.loads((pathlib.Path(__file__).resolve().parent / "synonyms.json").read_text())
    return _TABLE


def delete(text, rng, rate=0.10):
    blocks = []
    for block in text.strip().split("\n\n"):
        kept = [w for w in block.split(" ") if rng.random() >= rate]
        if kept:
            blocks.append(" ".join(kept))
    return "\n\n".join(blocks) + "\n"


def synonym(text, rng, rate=0.20):
    syn = table()
    spots = [m for m in re.finditer(r"[A-Za-z]+", text) if m.group(0).islower() and m.group(0) in syn]
    goal = int(rate * len(re.findall(r"[A-Za-z0-9']+", text)))
    chosen = sorted(rng.sample(spots, min(goal, len(spots))), key=lambda m: m.start())
    out, last = [], 0
    for m in chosen:
        out += [text[last:m.start()], rng.choice(syn[m.group(0)])]
        last = m.end()
    return "".join(out) + text[last:]


CHANNELS = {"none": lambda t, rng: t, "delete10": delete, "synonym20": synonym}


def apply(name, text, seed):
    return CHANNELS[name](text, random.Random("%s-%s" % (name, seed)))
