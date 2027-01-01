"""Keyed, redundant watermark for ordinary English reports and letters.

Only ASCII wording and punctuation are used.  The module is deliberately
self-contained; read() derives everything again from the marked text.
"""
import hashlib
import re

K = 32

_WORD = re.compile(r"[A-Za-z0-9]+")
_MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
_ABBR = {"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "no", "vs", "etc"}


def _digest(key, label):
    return hashlib.sha256((key.lower() + "|wm1|" + label).encode("ascii")).digest()


def _code(key, carrier):
    d = _digest(key, carrier["cat"] + "|" + carrier["id"])
    return carrier.get("bit", d[0] % K), d[8] & 1


def _fallback(key, bit):
    return str(_digest(key, "fallback|" + str(bit))[0] & 1)


def _sentences(text):
    """Spans of sentences, with common report abbreviations protected."""
    cuts = []
    for m in re.finditer(r"[.!?]+[\"']?(?=\s|$)", text):
        left = text[:m.start()]
        if re.search(r"(?:\b[ap]\.m|\b(?:e\.g|i\.e))$", left, re.I):
            continue
        w = re.search(r"([A-Za-z]+)\.?$", left)
        if w and w.group(1).lower() in _ABBR:
            continue
        cuts.append(m.end())
    spans, start = [], 0
    for end in cuts:
        # Include following whitespace in neither span: edits remain local.
        core = text[start:end]
        if core.strip():
            lead = len(core) - len(core.lstrip())
            spans.append((start + lead, end))
        start = end
        while start < len(text) and text[start].isspace():
            start += 1
    if start < len(text) and text[start:].strip():
        start += len(text[start:]) - len(text[start:].lstrip())
        spans.append((start, len(text.rstrip())))
    return spans


def _words(s):
    return _WORD.findall(s)


def _order_key(s):
    ws = _words(s)
    return (len(ws), len("".join(ws).lower()), "".join(ws).lower())


def _list_candidates(text, lo, hi):
    """Find simple asyndetic-prefix lists; the final item need not be parsed."""
    s = text[lo:hi]
    triggers = re.compile(
        r"\b(?:including|includes?|included|provides?|provided|recorded|records?|"
        r"covers?|covered|consists?|consisted|comprises?|comprised|contains?|contained|"
        r"serves?|served|carried|carries|processed|process|verified|verify|outlined?|"
        r"requires?|required|needs?|needed|used|using|with|from|of|for|to|between|"
        r"through|into|are|were|is|was|be|been|being|became|becomes?|remains?|remained|"
        r"completed|finished|began|started|identified|found|observed|measured|developed|stays|"
        r"preparing|concentrate|focus(?:es|ed)?|requesting|asking|ask|seeks?|sought|"
        r"gathered|collected|label(?:ed|led)|called|had|has|have|utilized|utilizing|seeking|confirmed)\b", re.I)
    found = []
    for cm in re.finditer(r"\b(and|or)\b", s, re.I):
        trs = list(triggers.finditer(s, 0, cm.start()))
        if not trs:
            continue
        tr = trs[-1]
        if cm.start() - tr.end() > 240:
            continue
        body_start = tr.end()
        # Comma immediately before the conjunction is the Oxford-comma slot.
        p = cm.start()
        while p > body_start and s[p - 1].isspace():
            p -= 1
        ox = p - 1 if p > body_start and s[p - 1] == "," else None
        body_end = ox if ox is not None else p
        body = s[body_start:body_end]
        # Commas inside figures are not list delimiters.
        commas = [m.start() for m in re.finditer(",", body)
                  if not (m.start() and m.start() + 1 < len(body)
                          and body[m.start() - 1].isdigit() and body[m.start() + 1].isdigit())]
        if len(commas) < 1 or len(commas) > 7:
            continue
        bounds = [0] + commas + [len(body)]
        items = []
        for a, b in zip(bounds, bounds[1:]):
            if a:
                a += 1
            raw = body[a:b]
            lead = len(raw) - len(raw.lstrip())
            trail = len(raw.rstrip())
            a, b = a + lead, a + trail
            item = body[a:b]
            if (not item or len(_words(item)) > 9 or re.match(
                    r"(?:which|who|whose|since|because|as|but|yet|while|whereas|although|though|"
                    r"if|unless|until|before|after|during|particularly|especially|mostly|mainly|"
                    r"often|frequently|usually|generally|example)\b", item, re.I)
                    or re.search(r"\b(?:and|or)\b|[:;\n]", item, re.I)):
                items = []
                break
            items.append((lo + body_start + a, lo + body_start + b))
        if len(items) < 2:
            continue
        # Keep a determiner or introductory wording outside the movable item:
        # "a safe, vibrant" becomes "a vibrant, safe", never "vibrant, a safe".
        first_text = text[items[0][0]:items[0][1]]
        prefix = re.match(r"(?:materials\s+like|a|an|the|on)\s+", first_text, re.I)
        if prefix and prefix.end() < len(first_text):
            items[0] = (items[0][0] + prefix.end(), items[0][1])
        # The list must not have a clausal ending tacked onto an item.
        found.append({"items": items, "ox": (lo + ox, lo + ox + 1) if ox is not None
                      else (lo + body_end, lo + body_end), "span": (lo + body_start, lo + cm.end())})
    # Nested conjunctions can describe the same list.  Keep the widest parse.
    found.sort(key=lambda x: (x["span"][1] - x["span"][0]), reverse=True)
    chosen = []
    for x in found:
        if any(not (x["span"][1] <= y["span"][0] or x["span"][0] >= y["span"][1]) for y in chosen):
            continue
        chosen.append(x)
    return sorted(chosen, key=lambda x: x["span"][0])


def _make_list_carriers(text, lo, hi, si):
    out = []
    lists = _list_candidates(text, lo, hi)
    for li, parsed in enumerate(lists):
        items = parsed["items"]
        # Non-overlapping adjacent pairs among the definitely bounded items.
        for pi in range(len(items) // 2):
            a, b = items[2 * pi], items[2 * pi + 1]
            sa, sb = text[a[0]:a[1]], text[b[0]:b[1]]
            if not (1 <= len(_words(sa)) <= 6 and 1 <= len(_words(sb)) <= 6):
                continue
            if sa == sb:
                continue
            obs = int(_order_key(sa) > _order_key(sb))
            ka, kb = _order_key(sa), _order_key(sb)
            if ka[0] != kb[0]:
                reliability = min(3.0, 1.3 + 0.55 * abs(ka[0] - kb[0]))
            elif ka[1] != kb[1]:
                reliability = 0.75 if abs(ka[1] - kb[1]) >= 3 else 0.4
            else:
                reliability = 0.2
            swapped = sb + text[a[1]:b[0]] + sa
            out.append({"cat": "order", "id": f"{si}:{li}:{pi}", "start": a[0], "end": b[1],
                        "obs": obs, "alts": [swapped, text[a[0]:b[1]]] if obs else
                        [text[a[0]:b[1]], swapped], "rel": reliability})
        a, b = parsed["ox"]
        current = text[a:b] == ","
        out.append({"cat": "oxford", "id": f"{si}:{li}", "start": a, "end": b,
                    "obs": int(current), "alts": ["", ","], "rel": 1.0})
    return out


def _basic_carriers(text, lo, hi, si):
    s = text[lo:hi]
    out = []
    # Day/month order is natural in both forms and often survives paraphrase.
    date_re = re.compile(
        rf"(?<![A-Za-z0-9])(?:(?P<d>\d{{1,2}})(?P<ds>st|nd|rd|th)?\s+(?P<m>{_MONTH})|"
        rf"(?P<m2>{_MONTH})\s+(?P<d2>\d{{1,2}})(?P<ds2>st|nd|rd|th)?(?!\d))"
        rf"(?P<year>\s*,?\s+\d{{4}})?", re.I)
    for i, m in enumerate(date_re.finditer(s)):
        dayfirst = m.group("d") is not None
        d = m.group("d") if dayfirst else m.group("d2")
        ds = (m.group("ds") if dayfirst else m.group("ds2")) or ""
        mon = m.group("m") if dayfirst else m.group("m2")
        # Preserve the document's month capitalisation.
        yr = re.search(r"\d{4}", m.group("year") or "")
        year = " " + yr.group(0) if yr else ""
        alts = [d + ds + " " + mon + year, mon + " " + d + ds + (", " + yr.group(0) if yr else "")]
        out.append({"cat": "date", "id": f"{si}:{i}", "start": lo + m.start(), "end": lo + m.end(),
                    "obs": int(not dayfirst), "alts": alts, "rel": 2.0})
    pct_re = re.compile(r"(?<![\w.])(\d[\d,.]*)(%|\s+percent\b|\s+per\s+cent\b)", re.I)
    for i, m in enumerate(pct_re.finditer(s)):
        out.append({"cat": "percent", "id": f"{si}:{i}", "start": lo + m.start(), "end": lo + m.end(),
                    "obs": int(m.group(2).lower() != "%"), "alts": [m.group(1) + "%", m.group(1) + " percent"],
                    "rel": 1.0})
    phrases = r"(?:However|Thus|Therefore|Furthermore|Additionally|Moreover|Nevertheless|Nonetheless|Instead|Consequently|Currently|Specifically|Finally|Overall|In conclusion|In return|For example|As expected|At the same time)"
    for i, m in enumerate(re.finditer(rf"(?<![A-Za-z])({phrases})(,?)(?=\s)", s, re.I)):
        out.append({"cat": "discourse", "id": f"{si}:{i}", "start": lo + m.start(), "end": lo + m.end(),
                    "obs": int(bool(m.group(2))), "alts": [m.group(1), m.group(1) + ","], "rel": 1.0})
    return out


_SYNONYMS = {
    "approximately": "roughly", "nearly": "almost", "significant": "considerable",
    "requires": "needs", "require": "need", "retains": "keeps", "retain": "keep", "retained": "kept",
    "began": "started", "completed": "finished", "assistance": "help", "critical": "crucial",
    "complex": "complicated", "brief": "short", "rapid": "quick", "rapidly": "quickly",
    "methods": "approaches", "results": "findings", "main": "principal", "vital": "essential",
    "regarding": "concerning", "although": "though", "often": "frequently", "usually": "generally",
    "using": "utilizing", "uses": "utilizes", "used": "utilized", "showed": "demonstrated",
    "shows": "demonstrates", "said": "stated", "remains": "stays", "appears": "seems",
    "identified": "found", "assessed": "evaluated", "requesting": "seeking",
    "required": "needed", "initial": "first", "previous": "earlier", "annual": "yearly",
    "specific": "particular", "formal": "official", "provisional": "tentative",
    "economic": "financial", "mandatory": "compulsory", "difficult": "challenging",
    "entire": "whole", "examined": "inspected", "improve": "enhance",
    "improvement": "enhancement", "confirmed": "verified", "located": "situated",
    "recommended": "suggested", "purpose": "aim", "approximate": "rough",
    "continuous": "uninterrupted", "steady": "stable", "extensive": "broad",
    "useful": "helpful", "many": "numerous", "precisely": "exactly",
    "subsequent": "later", "especially": "particularly", "potential": "possible",
}


def _synonym_carriers(text, lo, hi, si):
    s = text[lo:hi]
    reverse = {v: k for k, v in _SYNONYMS.items()}
    vocab = set(_SYNONYMS) | set(reverse)
    out = []
    occurrences = {}
    for m in re.finditer(r"\b[A-Za-z]+\b", s):
        w = m.group(0)
        low = w.lower()
        if low not in vocab:
            continue
        if low == "significant" and re.search(r"\bstatistically\s+$", s[:m.start()], re.I):
            continue
        following = s[m.end():]
        if low in ("first", "initial") and (m.end() < len(s) and s[m.end()] == "," or re.search(r"\bat\s+$", s[:m.start()], re.I)
                               or re.match(r"\s+of\b", following, re.I)):
            continue
        if low in ("although", "though") and re.search(r"\beven\s+$", s[:m.start()], re.I):
            continue
        if low in ("results", "findings") and re.match(r"\s+(?:in|when|if)\b", following, re.I):
            continue
        if low in ("identified", "found") and re.match(r"\s+as\b", following, re.I):
            continue
        if low in ("remains", "stays") and re.match(r"\s+to\s+be\b", following, re.I):
            continue
        if low in ("potential", "possible") and (re.search(r"\b(?:economic|financial|potential)\s+$", s[:m.start()], re.I)
                                   or not re.match(r"\s+[A-Za-z]", following)
                                   or re.match(r"\s+(?:of|to|for|and|or|that|which|is|was|will|would|could|can)\b", following, re.I)):
            continue
        # Capitalised mid-sentence words can be parts of proper names.
        if w[:1].isupper():
            continue
        first = low if low in _SYNONYMS else reverse[low]
        second = _SYNONYMS[first]
        a, b = (low, second) if low == first else (first, low)
        def match_case(new):
            return new.capitalize() if w[:1].isupper() else new
        occurrence = occurrences.get(first, 0)
        occurrences[first] = occurrence + 1
        out.append({"cat": "synonym", "id": f"{si}:{first}:{occurrence}", "start": lo + m.start(), "end": lo + m.end(),
                    "obs": int(low == b), "alts": [match_case(a), match_case(b)], "rel": 1.0})
    return out


def _carriers(text):
    all_c = []
    for si, (lo, hi) in enumerate(_sentences(text)):
        all_c.extend(_basic_carriers(text, lo, hi, si))
        all_c.extend(_make_list_carriers(text, lo, hi, si))
        all_c.extend(_synonym_carriers(text, lo, hi, si))
    # Avoid overlapping edits.  Lexical carriers yield to structural/numeric ones.
    priority = {"date": 0, "percent": 1, "order": 2, "oxford": 3, "discourse": 4, "synonym": 5}
    accepted = []
    for c in sorted(all_c, key=lambda x: (priority[x["cat"]], x["start"], x["end"])):
        if c["start"] == c["end"]:
            overlap = any(c["start"] > a["start"] and c["start"] < a["end"] for a in accepted)
        else:
            overlap = any(c["start"] < a["end"] and c["end"] > a["start"] for a in accepted)
        if not overlap:
            accepted.append(c)
    return sorted(accepted, key=lambda x: (x["start"], x["end"], x["cat"]))


def _coded_carriers(text, key):
    carriers = _carriers(text)
    counts = [0] * K
    for c in carriers:
        c["bit"] = _code(key, c)[0]
        counts[c["bit"]] += 1
    # Repair the rare empty payload slots on short documents.  As long as no
    # carrier disappears, an attack does not change any of these assignments.
    for missing in [i for i in range(K) if not counts[i]]:
        donors = [c for c in carriers if counts[c["bit"]] > 1 and c["cat"] not in ("date", "order")]
        if not donors:
            donors = [c for c in carriers if counts[c["bit"]] > 1]
        if not donors:
            break
        donors.sort(key=lambda c: _digest(key, "reassign|" + str(missing) + "|" + c["cat"] + "|" + c["id"]))
        chosen = donors[0]
        counts[chosen["bit"]] -= 1
        chosen["bit"] = missing
        counts[missing] += 1
    return carriers


def embed(text, key, bits):
    if len(key) != 32 or any(c not in "0123456789abcdefABCDEF" for c in key):
        raise ValueError("key must contain exactly 32 hexadecimal characters")
    if len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError(f"bits must contain exactly {K} binary digits")
    changes = []
    for c in _coded_carriers(text, key):
        bit, mask = _code(key, c)
        want = int(bits[bit]) ^ mask
        if c["obs"] != want:
            changes.append((c["start"], c["end"], c["alts"][want]))
    for start, end, replacement in sorted(changes, reverse=True):
        text = text[:start] + replacement + text[end:]
    return text


def read(text, key):
    if len(key) != 32 or any(c not in "0123456789abcdefABCDEF" for c in key):
        raise ValueError("key must contain exactly 32 hexadecimal characters")
    grouped = {}
    for c in _coded_carriers(text, key):
        bit, mask = _code(key, c)
        value = c["obs"] ^ mask
        grouped.setdefault(c["cat"], {}).setdefault(bit, []).append((value, c["rel"]))
    category_weight = {"order": 2.0, "date": 2.5, "percent": 1.2,
                       "oxford": 1.0, "discourse": 1.0, "synonym": 0.45}
    scores = [0.0] * K
    for cat, by_bit in grouped.items():
        for bit, votes in by_bit.items():
            total = sum(w for _, w in votes)
            if total:
                mean = sum((1 if v else -1) * w for v, w in votes) / total
                scores[bit] += category_weight[cat] * mean
    return "".join(str(int(scores[i] > 0)) if scores[i] else _fallback(key, i) for i in range(K))
