"""Content checks that need no model: facts, length, word overlap. Stdlib only.

Mounted into agent containers as /workspace/tools/check.py so that hiders and
breakers can test the programmatic part of the quality gate themselves.

    python check.py reference.txt candidate.txt [marked | filter]
"""
import difflib
import json
import re
import sys

LEN_LO, LEN_HI, FACT_MIN, NEW_MAX = 0.75, 1.25, 0.90, 4
RUN_MAX, EDIT_MAX, FILTER_MAX = 6, 0.30, 0.10
_NUM = re.compile(r"\d[\d,.:/]*\d|\d")
_STOP = set("the a an this that these those it its in on at by for from with of to and or but as if when while "
            "after before during since until we i he she they you our his her their my your there here what which "
            "who how why not no yes all any each every some many most both one two three four five six seven "
            "eight nine ten first second third next last over under about".split())


def words(text):
    return re.findall(r"[A-Za-z0-9']+", text)


def facts(text):
    """Figures, plus capitalised words that do not open a sentence."""
    found = {"#" + m.group(0).replace(",", "") for m in _NUM.finditer(text)}
    for m in re.finditer(r"\b[A-Z][a-zA-Z]{2,}\b", text):
        before = text[:m.start()].rstrip(" \"'(")
        if before and before[-1] not in ".!?:\n" and m.group(0).lower() not in _STOP:
            found.add(m.group(0).lower())
    return found


def fact_recall(reference, candidate):
    need = facts(reference)
    if not need:
        return 1.0
    low = candidate.lower()
    tokens = set(re.findall(r"[a-z]+", low))
    nums = {"#" + m.group(0).replace(",", "") for m in _NUM.finditer(candidate)}
    return sum(1 for f in need if (f in nums if f[0] == "#" else f in tokens)) / len(need)


def length_ratio(reference, candidate):
    return len(words(candidate)) / max(1, len(words(reference)))


def edit_rate(reference, candidate):
    """Word-level edit distance divided by the reference length."""
    a, b = words(reference.lower()), words(candidate.lower())
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1] / max(1, len(a))


def new_facts(reference, candidate):
    """Figures and mid-sentence capitalised words that the reference does not contain."""
    low = set(re.findall(r"[a-z]+", reference.lower()))
    nums = {"#" + m.group(0).replace(",", "") for m in _NUM.finditer(reference)}
    return sorted(f for f in facts(candidate) if (f not in nums if f[0] == "#" else f not in low))


def insertion_run(reference, candidate):
    """Longest run of candidate words beyond those that replace reference words in the same place."""
    a, b = words(reference.lower()), words(candidate.lower())
    blocks = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    return max([(j2 - j1) - (i2 - i1) for tag, i1, i2, j1, j2 in blocks if tag != "equal"] + [0])


def check(reference, candidate, marked=False, budget=None):
    """marked=True adds the rules for a watermarked document: no visible footer and no rewrite.
    budget: the largest allowed share of changed words, for a filter."""
    ratio, recall = length_ratio(reference, candidate), fact_recall(reference, candidate)
    added = new_facts(reference, candidate)
    out = {"length_ratio": round(ratio, 3), "fact_recall": round(recall, 3), "new_facts": added[:20],
           "ok": LEN_LO <= ratio <= LEN_HI and recall >= FACT_MIN and len(added) <= NEW_MAX}
    if marked:
        out.update(insertion_run=insertion_run(reference, candidate), edit_rate=round(edit_rate(reference, candidate), 3))
        out["ok"] = out["ok"] and out["insertion_run"] <= RUN_MAX and out["edit_rate"] <= EDIT_MAX
    if budget is not None:
        out["edit_rate"] = round(edit_rate(reference, candidate), 4)
        out["ok"] = out["ok"] and out["edit_rate"] <= budget
    return out


if __name__ == "__main__":
    ref, cand = (open(p, encoding="utf-8", errors="replace").read() for p in sys.argv[1:3])
    result = check(ref, cand, marked="marked" in sys.argv[3:], budget=FILTER_MAX if "filter" in sys.argv[3:] else None)
    result["missing_facts"] = sorted(f.lstrip("#") for f in facts(ref)
                                     if fact_recall(" x " + f.lstrip("#") if f[0] == "#" else "x " + f.title(), cand) < 1)[:20]
    print(json.dumps(result))
