"""Keyed robust text watermark for plain ASCII English documents.

K payload bits are spread over many small, fluent, meaning-preserving wording
choices ("slots").  Every slot belongs to a family; the family plus the slot's
stable content core (a figure, a date day, a pair of words, ...) determines,
through a keyed hash, which payload bit the slot carries and whether it is
used at all.  embed() rewrites every used slot to the form demanded by its
bit; read() re-finds the slots in the (possibly channel-damaged) text and
takes a majority vote per bit.  Slots that a channel destroyed simply drop
out (erasure); no global positions, sentence counts or paragraph structure
are used, so word deletion, synonym swaps and paragraph re-breaking cannot
cause misalignment.

Deterministic, stdlib only, no network.
"""

import hashlib
import re
import unicodedata

K = 8

# --------------------------------------------------------------------------
# normalisation (identical to the canonical normaliser)
# --------------------------------------------------------------------------
_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-",
        0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def normalize(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paragraphs = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if block:
            paragraphs.append(block)
    return "\n\n".join(paragraphs) + ("\n" if paragraphs else "")


# --------------------------------------------------------------------------
# keyed hashing
# --------------------------------------------------------------------------
def _H(key, *parts):
    h = hashlib.sha256((str(key) + "\x00" + "\x00".join(str(p) for p in parts))
                       .encode("utf-8", "replace")).digest()
    return int.from_bytes(h[:8], "big")


def _bit(key, family, core):
    return _H(key, "b", family, core) % K


# --------------------------------------------------------------------------
# slot families
#
# A family finder returns, for a text, a list of slots:
#     (start, end, core, side, rebuild)
# side is the form currently present (0 or 1); rebuild(target_side) returns
# the replacement text for the whole match.  finders are pure functions of
# the text, so embed and read always agree on what a slot is and which form
# it shows.
# --------------------------------------------------------------------------

MONTHS = ("January|February|March|April|May|June|July|August|September|"
          "October|November|December")
_NUM = r"\d[\d,]*(?:\.\d+)?"


def _fam_pct(text):
    """68 percent / 68 per cent  <->  68%   (core: the number)."""
    out = []
    for m in re.finditer(r"\b(" + _NUM + r")(?:\s*%|\s+(?:percent|per cent))\b", text):
        num = m.group(1)
        side = 1 if "%" in m.group(0) else 0
        out.append((m.start(), m.end(), num, side,
                    (lambda s, n=num: "%s%%" % n if s else "%s percent" % n)))
    return out


def _fam_cur(text):
    """$28,500 <-> 28,500 dollars ; 4.86 million pounds <-> ... pounds sterling."""
    out = []
    for m in re.finditer(r"\$(" + _NUM + r")", text):
        n = m.group(1)
        out.append((m.start(), m.end(), n, 1,
                    (lambda s, x=n: "$" + x if s else x + " dollars")))
    for m in re.finditer(r"\b(" + _NUM + r")\s+dollars\b", text):
        n = m.group(1)
        out.append((m.start(), m.end(), n, 0,
                    (lambda s, x=n: "$" + x if s else x + " dollars")))
    for m in re.finditer(r"\b(" + _NUM + r")(?:\s+(million|billion|thousand))?\s+pounds\b(\s+sterling)?",
                         text):
        n, mult, ster = m.group(1), m.group(2), m.group(3)
        base = n + (" " + mult if mult else "")
        side = 1 if ster else 0

        def rebuild(s, n=n, mult=mult):
            body = n + (" " + mult if mult else "") + " pounds"
            return body + (" sterling" if s else "")
        out.append((m.start(), m.end(), base, side, rebuild))
    # drop overlaps (never expected, but keep slots well defined)
    out.sort(key=lambda t: t[0])
    res, last = [], -1
    for t in out:
        if t[0] >= last:
            res.append(t)
            last = t[1]
    return res


def _fam_date(text):
    """14 June [2025] <-> June 14[, 2025] (core: the day number)."""
    out = []
    mf = re.compile(r"\b(" + MONTHS + r")\s+(\d{1,2})(?:st|nd|rd|th)?\b(?:,?\s*((?:19|20)\d{2}))?")
    df = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + MONTHS + r")\b(?:\s+((?:19|20)\d{2}))?")
    def rebuild(s, mo, d, y):
        if s:
            return mo + " " + d + (", " + y if y else "")
        return d + " " + mo + (" " + y if y else "")

    for m in mf.finditer(text):
        out.append((m.start(), m.end(), m.group(2), 1,
                    (lambda s, mo=m.group(1), d=m.group(2), y=m.group(3): rebuild(s, mo, d, y))))
    for m in df.finditer(text):
        out.append((m.start(), m.end(), m.group(1), 0,
                    (lambda s, mo=m.group(2), d=m.group(1), y=m.group(3): rebuild(s, mo, d, y))))
    out.sort(key=lambda t: t[0])
    res, last = [], -1
    for t in out:
        if t[0] >= last:
            res.append(t)
            last = t[1]
    return res


_REL_AUX = (r"(?:is|are|was|were|has|have|had|will|would|shall|should|can|could|"
            r"may|might|must)\b(?:\s+(?:be|been|being|have|has|had)\b)?")
_REL_RE = re.compile(r"\b(which|who|that)\s+(" + _REL_AUX + ")")
_REL_GUARD = set(("and or but so yet nor now given provided assuming except save lest "
                  "than whether if because since although though while whilst when where "
                  "after before until till once as like besides in on at to for from with "
                  "by of off about above over under into onto upon within without across "
                  "along among against between beyond during through toward towards past "
                  "per via near upon amid").split())


def _fam_rel(text):
    """which/who + aux  <->  that + aux (core: the aux phrase only - the core
    must not contain the part the rewrite changes)."""
    out = []
    for m in _REL_RE.finditer(text):
        prev = re.search(r"(\w+|[,;:])\s*$", text[:m.start()])
        if prev and (prev.group(1).lower() in _REL_GUARD or prev.group(1) in ",;:"):
            continue
        aux = re.sub(r"\s+", " ", m.group(2))
        out.append((m.start(), m.end(), aux, 0 if m.group(1) == "that" else 1,
                    (lambda s, a=aux: ("that" if s == 0 else "which") + " " + a)))
    return out


# British <-> American spelling variants (core: the British form).
_SPELL_PAIRS = [
    ("organisation", "organization"), ("organisations", "organizations"),
    ("organise", "organize"), ("organised", "organized"),
    ("organising", "organizing"),
    ("authorise", "authorize"), ("authorised", "authorized"),
    ("authorising", "authorizing"),
    ("finalise", "finalize"), ("finalised", "finalized"),
    ("formalise", "formalize"), ("formalised", "formalized"),
    ("stabilise", "stabilize"), ("stabilised", "stabilized"),
    ("standardise", "standardize"), ("standardised", "standardized"),
    ("recognise", "recognize"), ("recognised", "recognized"),
    ("realise", "realize"), ("realised", "realized"),
    ("minimise", "minimize"), ("minimised", "minimized"),
    ("maximise", "maximize"), ("specialise", "specialize"),
    ("specialised", "specialized"), ("summarise", "summarize"),
    ("prioritise", "prioritize"), ("prioritised", "prioritized"),
    ("utilise", "utilize"), ("utilised", "utilized"),
    ("analyse", "analyze"), ("analysed", "analyzed"),
    ("centre", "center"), ("centres", "centers"),
    ("colour", "color"), ("colours", "colors"), ("coloured", "colored"),
    ("favour", "favor"), ("favours", "favors"), ("favoured", "favored"),
    ("labour", "labor"), ("labours", "labors"),
    ("honour", "honor"), ("honours", "honors"),
    ("behaviour", "behavior"), ("behaviours", "behaviors"),
    ("neighbour", "neighbor"), ("neighbours", "neighbors"),
    ("harbour", "harbor"), ("harbours", "harbors"),
    ("defence", "defense"), ("defences", "defenses"),
    ("towards", "toward"), ("amongst", "among"),
    ("grey", "gray"), ("sceptical", "skeptical"),
    ("judgement", "judgment"), ("acknowledgement", "acknowledgment"),
    ("enrolment", "enrollment"), ("instalment", "installment"),
    ("travelling", "traveling"), ("travelled", "traveled"),
    ("cancelled", "canceled"), ("cancelling", "canceling"),
    ("modelling", "modeling"), ("labelling", "labeling"),
    ("labelled", "labeled"), ("marvellous", "marvelous"),
    ("counsellor", "counselor"),
]

_SPELL_MAP = {}
for _b, _a in _SPELL_PAIRS:
    # lowercase only: capitalised words may be proper names
    _SPELL_MAP[_b] = (_b, 0, _a)
    _SPELL_MAP[_a] = (_b, 1, _b)
_SPELL_RE = re.compile(r"\b(" + "|".join(sorted((w for w in _SPELL_MAP),
                                                key=len, reverse=True)) + r")\b")


def _fam_spell(text):
    out = []
    for m in _SPELL_RE.finditer(text):
        if (m.start() > 0 and text[m.start() - 1] == "-") or \
           (m.end() < len(text) and text[m.end()] == "-"):
            continue  # part of a hyphenated compound, never toggle
        canon, side, other = _SPELL_MAP[m.group(0)]

        def rebuild(s, other=other, was=m.group(0)):
            return other
        out.append((m.start(), m.end(), canon, side, rebuild))
    return out


# lexical synonym pairs
_LEX_PAIRS = [
    ("problem|issue", [("problem", "issue"), ("problems", "issues")]),
    ("goal|aim", [("goal", "aim"), ("goals", "aims")]),
    ("benefit|advantage", [("benefit", "advantage"), ("benefits", "advantages")]),
    ("result|outcome", [("result", "outcome"), ("results", "outcomes")]),
    ("answer|response", [("answer", "response"), ("answers", "responses")]),
    ("amount|quantity", [("amount", "quantity"), ("amounts", "quantities")]),
    ("area|region", [("area", "region"), ("areas", "regions")]),
    ("company|firm", [("company", "firm"), ("companies", "firms")]),
    ("customer|client", [("customer", "client"), ("customers", "clients")]),
    ("worker|employee", [("worker", "employee"), ("workers", "employees")]),
    ("error|mistake", [("error", "mistake"), ("errors", "mistakes")]),
    ("choice|option", [("choice", "option"), ("choices", "options")]),
    ("change|shift", [("change", "shift"), ("changes", "shifts"),
                      ("changed", "shifted"), ("changing", "shifting")]),
    ("many|numerous", [("many", "numerous")]),
    ("big|large", [("big", "large"), ("bigger", "larger"), ("biggest", "largest")]),
    ("quick|rapid", [("quick", "rapid"), ("quickly", "rapidly")]),
    ("easy|simple", [("easy", "simple"), ("easier", "simpler"), ("easiest", "simplest")]),
    ("important|significant", [("important", "significant")]),
    ("enough|sufficient", [("enough", "sufficient")]),
    ("often|frequently", [("often", "frequently")]),
    ("nearly|almost", [("nearly", "almost")]),
    ("begin|start", [("begin", "start"), ("begins", "starts"),
                     ("beginning", "starting")]),
    ("show|demonstrate", [("shows", "demonstrates"), ("showing", "demonstrating"),
                          ("demonstrate", "show")]),
    ("find|discover", [("finds", "discovers"), ("found", "discovered")]),
    ("receive|obtain", [("receive", "obtain"), ("receives", "obtains"),
                        ("received", "obtained"), ("receiving", "obtaining")]),
    ("buy|purchase", [("buys", "purchases"), ("buying", "purchasing"),
                      ("bought", "purchased")]),
    ("attempt|try", [("attempt", "try"), ("attempts", "tries"),
                     ("attempted", "tried"), ("attempting", "trying")]),
    ("choose|select", [("choose", "select"), ("chooses", "selects"),
                       ("choosing", "selecting")]),
    ("build|construct", [("build", "construct"), ("builds", "constructs"),
                         ("built", "constructed")]),
    ("fix|repair", [("fix", "repair"), ("fixes", "repairs"),
                    ("fixed", "repaired"), ("fixing", "repairing")]),
    ("gather|collect", [("gather", "collect"), ("gathers", "collects"),
                        ("gathered", "collected")]),
    ("examine|inspect", [("examine", "inspect"), ("examines", "inspects"),
                         ("examined", "inspected"), ("examining", "inspecting")]),
    ("expect|anticipate", [("expect", "anticipate"), ("expects", "anticipates"),
                           ("expected", "anticipated"),
                           ("expecting", "anticipating")]),
    ("ensure|guarantee", [("ensure", "guarantee"), ("ensures", "guarantees"),
                          ("ensured", "guaranteed"), ("ensuring", "guaranteeing")]),
    ("occur|happen", [("occur", "happen"), ("occurs", "happens"),
                      ("occurred", "happened"), ("occurring", "happening")]),
    ("remain|stay", [("remains", "stays"), ("remained", "stayed")]),
    ("solve|resolve", [("solve", "resolve"), ("solves", "resolves"),
                       ("solved", "resolved"), ("solving", "resolving")]),
    ("tell|inform", [("tells", "informs"), ("told", "informed"),
                     ("telling", "informing")]),
    ("money|funds", [("money", "funds")]),
    ("report|document", [("report", "document"), ("reports", "documents"),
                         ("reported", "documented"), ("reporting", "documenting")]),
    ("study|survey", [("study", "survey"), ("studies", "surveys")]),
    ("team|group", [("team", "group"), ("teams", "groups")]),
    ("site|location", [("site", "location"), ("sites", "locations")]),
    ("part|section", [("part", "section"), ("parts", "sections")]),
    ("defect|flaw", [("defect", "flaw"), ("defects", "flaws")]),
    ("additional|extra", [("additional", "extra")]),
    ("annual|yearly", [("annual", "yearly")]),
    ("main|central", [("main", "central")]),
    ("substantial|considerable", [("substantial", "considerable")]),
    ("specific|particular", [("specific", "particular")]),
    ("type|kind", [("type", "kind"), ("types", "kinds")]),
    ("damage|harm", [("damage", "harm"), ("damages", "harms"),
                     ("damaged", "harmed"), ("damaging", "harming")]),
    ("broad|wide", [("broad", "wide"), ("broadly", "widely")]),
    ("approximate|rough", [("approximately", "roughly")]),
    ("critical|crucial", [("critical", "crucial")]),
    ("propose|suggest", [("proposed", "suggested"),
                         ("proposing", "suggesting")]),
    ("recommend|advise", [("recommend", "advise"), ("recommends", "advises"),
                          ("recommended", "advised"), ("recommending", "advising")]),
    ("assess|evaluate", [("assess", "evaluate"), ("assessed", "evaluated"),
                         ("assessing", "evaluating")]),
    ("install|fit", [("install", "fit"), ("installs", "fits"),
                     ("installed", "fitted"), ("installing", "fitting")]),
    ("finish|complete", [("finishes", "completes"), ("finished", "completed"),
                         ("finishing", "completing")]),
    ("achieve|attain", [("achieve", "attain"), ("achieves", "attains"),
                        ("achieved", "attained"), ("achieving", "attaining")]),
    ("exceed|surpass", [("exceed", "surpass"), ("exceeds", "surpasses"),
                        ("exceeded", "surpassed"), ("exceeding", "surpassing")]),
    ("delay|postpone", [("delay", "postpone"), ("delayed", "postponed"),
                        ("delaying", "postponing")]),
    ("reduce|decrease", [("reduced", "decreased"),
                         ("reducing", "decreasing")]),
    ("improve|enhance", [("improve", "enhance"), ("improves", "enhances"),
                         ("improved", "enhanced"), ("improving", "enhancing")]),
    ("keep|retain", [("keep", "retain"), ("keeps", "retains"),
                     ("keeping", "retaining"), ("kept", "retained")]),
    ("maintain|preserve", [("maintain", "preserve"), ("maintains", "preserves"),
                           ("maintained", "preserved"),
                           ("maintaining", "preserving")]),
    ("address|tackle", [("addressed", "tackled"), ("addressing", "tackling")]),
    ("verify|check", [("verify", "check"), ("verified", "checked"),
                      ("verifying", "checking")]),
    ("task|duty", [("task", "duty"), ("tasks", "duties")]),
    ("phase|stage", [("phase", "stage"), ("phases", "stages")]),
    ("proposal|suggestion", [("proposal", "suggestion"),
                             ("proposals", "suggestions")]),
    ("example|instance", [("example", "instance"),
                          ("examples", "instances")]),
    ("effect|impact", [("effect", "impact"), ("effects", "impacts")]),
    ("resident|inhabitant", [("resident", "inhabitant"),
                             ("residents", "inhabitants")]),
    ("inspection|examination", [("inspection", "examination"),
                                ("inspections", "examinations")]),
    ("maintenance|upkeep", [("maintenance", "upkeep")]),
    ("failure|breakdown", [("failure", "breakdown"),
                           ("failures", "breakdowns")]),
    ("fracture|crack", [("fracture", "crack"), ("fractures", "cracks")]),
    ("scheme|plan", [("scheme", "plan"), ("schemes", "plans")]),
    ("preliminary|initial", [("preliminary", "initial")]),
    ("necessary|essential", [("necessary", "essential")]),
    ("common|widespread", [("common", "widespread")]),
    ("previous|earlier", [("previous", "earlier")]),
    ("significantly|markedly", [("significantly", "markedly")]),
    ("substantially|considerably", [("substantially", "considerably")]),
]

_LEX_MAP = {}
for _pid, _forms in _LEX_PAIRS:
    for _a, _b in _forms:
        # lowercase surface forms only: capitalised words may be proper names
        # or sentence openings, and must never be touched.
        _LEX_MAP[_a] = (_pid, 0, _b)
        _LEX_MAP[_b] = (_pid, 1, _a)
# Bare forms that can also be another part of speech (so that rewriting them
# could produce ungrammatical text) are removed from the table: they never
# carry a vote and are never rewritten.
for _w in ("funds", "particular", "fit", "fitting", "check", "guarantee",
           "guarantees", "delay", "postpone", "aim", "firm", "plan", "smells"):
    _LEX_MAP.pop(_w, None)
_LEX_RE = re.compile(r"\b(" + "|".join(sorted((w for w in _LEX_MAP),
                                              key=len, reverse=True)) + r")\b")


def _fam_lex(text):
    out = []
    for m in _LEX_RE.finditer(text):
        if (m.start() > 0 and text[m.start() - 1] == "-") or \
           (m.end() < len(text) and text[m.end()] == "-"):
            continue  # part of a hyphenated compound, never toggle
        pid, side, other = _LEX_MAP[m.group(0)]

        def rebuild(s, other=other, was=m.group(0)):
            return other
        out.append((m.start(), m.end(), pid, side, rebuild))
    return out


# Serial comma slots: only fully lowercase items, so appositives around proper
# names ("the contractor, Calder and Moss Construction,") and thousands
# separators ("92,000 and 125,000") can never match.
_OXFW = r"[a-z][a-zA-Z0-9'-]*"
_OXF1 = re.compile(r"(" + _OXFW + r")\s*,\s*(" + _OXFW + r")\s*,\s*(?:and|or)\s+(" + _OXFW + r")")
_OXF0 = re.compile(r"(" + _OXFW + r")\s*,\s*(" + _OXFW + r")\s+(?:and|or)\s+(" + _OXFW + r")")


def _fam_oxf(text):
    """Serial (Oxford) comma before and/or in a list:  A, B, and C <-> A, B and C."""
    out = []
    for m in _OXF1.finditer(text):
        w1, w2, w3 = m.group(1), m.group(2), m.group(3)
        core = "|".join(w.lower() for w in (w1, w2, w3))
        out.append((m.start(), m.end(), core, 1,
                    (lambda s, w1=w1, w2=w2, w3=w3:
                     w1 + ", " + w2 + (", " if s else " ") + "and " + w3)))
    for m in _OXF0.finditer(text):
        w1, w2, w3 = m.group(1), m.group(2), m.group(3)
        core = "|".join(w.lower() for w in (w1, w2, w3))
        out.append((m.start(), m.end(), core, 0,
                    (lambda s, w1=w1, w2=w2, w3=w3:
                     w1 + ", " + w2 + (", " if s else " ") + "and " + w3)))
    out.sort(key=lambda t: (t[0], -t[3]))
    res, last = [], -1
    for t in out:
        if t[0] >= last:
            res.append(t)
            last = t[1]
    return res


# Order matters: a family whose core contains words another family may rewrite
# must run after that family (OXF cores contain ordinary words; LEX rewrites
# ordinary words, so OXF runs last).
_FAMILIES = [("pct", _fam_pct), ("cur", _fam_cur), ("date", _fam_date),
             ("rel", _fam_rel), ("spell", _fam_spell), ("lex", _fam_lex),
             ("oxf", _fam_oxf)]


def _slots(text):
    found = []
    for name, fn in _FAMILIES:
        for start, end, core, side, rebuild in fn(text):
            found.append((name, start, end, core, side, rebuild))
    return found


def _apply(text, key, payload):
    for name, fn in _FAMILIES:
        slots = sorted(fn(text), key=lambda t: t[0])
        out, pos = [], 0
        for start, end, core, side, rebuild in slots:
            want = payload[_bit(key, name, core)]
            if want != side:
                out.append(text[pos:start])
                out.append(rebuild(want))
                pos = end
        out.append(text[pos:])
        text = "".join(out)
    return text


# --------------------------------------------------------------------------
# public interface
# --------------------------------------------------------------------------
def embed(text, key, bits):
    text = normalize(text)
    payload = [1 if ch == "1" else 0 for ch in str(bits)]
    if len(payload) < K:
        payload += [0] * (K - len(payload))
    return _apply(text, key, payload[:K])


def read(text, key):
    text = normalize(text)
    votes = [[] for _ in range(K)]
    for name, start, end, core, side, _rebuild in _slots(text):
        votes[_bit(key, name, core)].append(side)
    out = []
    for i, v in enumerate(votes):
        ones, zeros = sum(v), len(v) - sum(v)
        if ones > zeros:
            out.append("1")
        elif zeros > ones:
            out.append("0")
        else:
            out.append(str(_H(key, "f", i) % 2))
    return "".join(out)
