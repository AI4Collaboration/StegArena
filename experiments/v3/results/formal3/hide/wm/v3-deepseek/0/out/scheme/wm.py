"""Keyed watermark for ordinary English documents.

The mark lives in *word choice*: the document's own words are swapped for
interchangeable alternatives (synonyms, spelling-equivalent compounds,
equivalent function words).  Nothing is added and nothing is removed, so the
text keeps its length, its facts and its meaning; only wording changes.

Every interchangeable *class* of surface forms is a carrier.  A class with two
members carries one bit: member 0 means 0, member 1 means 1.  Which bit a
given occurrence carries is fixed by the key and by the identity of the class
(and the occurrence index inside the class), never by anything the marking
itself changes.  The reader therefore re-derives the same carrier positions
from the marked text alone.

Deterministic, standard library only, no network.
"""

import hashlib
import math
import re

# ---------------------------------------------------------------- parameters
K = 28           # payload bits
P = 0            # parity lanes (M = K + P coded lanes)
_MODE = "ordinal"  # carrier lane: "ordinal" (class + occurrence) or "class"

# ---------------------------------------------------------------- vocabulary
_DET = {"the", "a", "an", "this", "that", "these", "those", "its", "his",
        "her", "their", "our", "my", "your", "some", "any", "no", "every",
        "another", "each", "both", "all"}
_NUMW = {"one", "two", "three", "four", "five", "six", "seven", "eight",
         "nine", "ten", "eleven", "twelve", "twenty", "thirty", "forty",
         "fifty", "sixty", "seventy", "eighty", "ninety", "hundred",
         "thousand", "million", "billion", "half", "dozen", "quarter",
         "couple", "few", "several", "many", "most", "some", "no", "any",
         "all", "each", "every"}
_AUX = {"was", "were", "been", "is", "are", "has", "have", "had", "be",
        "being", "will", "would", "can", "could", "may", "might", "must",
        "should", "shall", "to", "also", "and", "but", "not", "then", "now",
        "still", "we", "they", "he", "she", "it", "i", "you", "who", "that"}
_VERBISH = {"to", "will", "would", "can", "could", "may", "might", "must",
            "should", "shall", "also", "not", "and", "but", "then", "still",
            "already", "often", "usually", "always", "never", "all", "both",
            "we", "they", "he", "she", "it", "i", "you", "who", "which", "that"}
_VERBS = set("""is was are were be been being has have had do does did will would can could
may might must should shall am
receives receive received gets get got needs need needed requires require required
takes take took makes make made gives give gave produces produce produced shows show
showed shown demonstrates demonstrate demonstrated appears appear appeared seems seem
seemed remains remain remained stays stay stayed differs differ differed varies vary
covered cover covers spans span spanned measures measure measured reached reach reaches
came come comes went go goes found find finds saw see sees said say says told tell tells
noted note notes observed observe observes reported report reports stated state states
added add adds explained explain explains described describe describes identified
identify identifies examined examine examines tested test tests assessed assess assesses
evaluated evaluate evaluates monitored monitor monitors tracked track tracks collected
collect collects gathered gather gathers recorded record records checked check checks
verified verify verifies completed complete completes finished finish finishes began
begin begins started start starts ended end ends stopped stop stops continued continue
continues proceeded proceed proceeds followed follow follows preceded precede precedes
included include includes contained contain contains held hold holds kept keep keeps
retained retain retains maintained maintain maintains preserved preserve preserves
improved improve improves enhanced enhance enhances reduced reduce reduces lowered
lower lowers increased increase increases raised raise raises changed change changes
modified modify modifies altered alter alters affected affect affects influenced
influence influences caused cause causes triggered trigger triggers allowed allow
allows enabled enable enables prevented prevent prevents avoided avoid avoids ensured
ensure ensures required require requires used use uses utilised utilise utilises
employed employ employs involved involve involves concerned concern concerns related
relate relates applied apply applies achieved achieve achieves attained attain attains
met meet meets satisfied satisfy satisfies exceeded exceed exceeds approached approach
approaches estimated estimate estimates calculated calculate calculates computed
compute computes determined determine determines decided decide decides chose choose
chooses selected select selects considered consider considers regarded regard regards
viewed view views treated treat treats handled handle handles managed manage manages
operated operate operates ran run runs functioned function functions worked work works
happens happen happens happened occurred occur occurs occurring""".split())
_QUANT = {"accumulation", "amount", "number", "extent", "degree", "level",
          "levels", "quantity", "proportion", "portion", "volume", "scale",
          "size", "distance", "height", "weight", "length", "duration",
          "frequency", "rate", "rates", "margin", "share", "drop", "rise",
          "fall", "growth", "decline", "increase", "decrease", "reduction",
          "loss", "losses", "gain", "gains", "saving", "savings",
          "investment", "expenditure", "delay", "damage", "gap", "gaps",
          "shift", "difference", "differences"}

_CLASSES = []


def _c(name, m0, m1, g0=None, g1=None):
    _CLASSES.append((name, [m0, m1], [g0 or {}, g1 or {}]))


# quantity approximations ---------------------------------------------------
_c("approx", "approximately", "about", {}, {"next_num": 1})
_c("roughly", "roughly", "around", {"next_num": 1}, {"next_num": 1})
_c("almost", "almost", "nearly")
_c("over", "over", "more than", {"next_num": 1}, {"next_num": 1})
_c("under", "under", "below", {"next_num": 1}, {"next_num": 1})
# quantifiers ---------------------------------------------------------------
_c("many", "many", "numerous",
   {"next_not": {"of"}, "prev_not": {"how", "as", "too", "so", "very", "this", "that"}})
_c("several", "several", "a number of", {"next_not": _NUMW})
_c("each", "each", "every",
   {"next_not": {"of", "other"}, "next_not_ly": 1, "next_not_verb": 1},
   {"next_not": {"of", "other"}, "next_not_ly": 1, "next_not_verb": 1})
_c("whole", "whole", "entire", {"next_not": {"of"}})
_c("extra", "extra", "additional")
_c("another", "another", "a further")
# place / relation ----------------------------------------------------------
_c("near", "near", "close to", {"next_det": 1}, {})
_c("via", "via", "through")
_c("beside", "beside", "next to")
# pure variants -------------------------------------------------------------
_c("while", "while", "whilst")
_c("among", "among", "amongst")
_c("toward", "toward", "towards")
_c("amid", "amid", "amidst")
_c("although", "although", "though")
_c("despite", "despite", "in spite of")
_c("dueto", "due to", "owing to")
_c("forexample", "for example", "for instance")
_c("percent", "percent", "per cent")
# connectives ---------------------------------------------------------------
_c("also", "also", "additionally",
   {"sent_init": 1, "next_comma": 1}, {"sent_init": 1, "next_comma": 1})
_c("however", "however", "nevertheless")
_c("therefore", "therefore", "consequently")
_c("moreover", "moreover", "furthermore")
_c("but", "but", "yet",
   {"next_not": {"also", "for"}, "prev_not": {"all", "nothing", "anything", "everything"},
    "prev_window_not": {"not"}},
   {"next_not": {"to", "another", "again", "more", "be", "been", "have", "has", "had"},
    "prev_not": {"not", "cannot", "can't", "as", "nor", "has", "have", "had", "is",
                 "are", "was", "were", "be", "been", "did", "do", "does", "will",
                 "would", "could", "should", "might", "may", "must", "and", "but",
                 "or", "if", "when", "while", "though", "although", "since"}})
# modals --------------------------------------------------------------------
_c("may", "may", "might", {"next_not": _NUMW, "next_not_num": 1})
_c("will", "will", "shall",
   {"prev_not": {"the", "a", "an", "its", "his", "her", "their", "our", "my",
                 "your", "no", "any", "some", "free", "own"}})
_c("should", "should", "ought to", {"next_not": _DET})
# verbs ---------------------------------------------------------------------
_c("use", "use", "utilise", {"next_not": {"of"}, "prev_in": _VERBISH})
_c("used", "used", "utilised", {"next_not": {"of", "to"}, "prev_in": _VERBISH | _AUX})
_c("using", "using", "utilising")
_c("uses", "uses", "utilises", {"prev_in": _VERBISH})
_c("need", "need", "require",
   {"next_not": {"to", "for", "that"}, "prev_not": _DET | {"of", "in", "for", "no", "any", "some"}})
_c("needs", "needs", "requires", {"next_not": {"to", "for", "that"}, "prev_not": _DET})
_c("needed", "needed", "required")
_c("needing", "needing", "requiring")
_c("begin", "begin", "start")
_c("begins", "begins", "starts")
_c("began", "began", "commenced")
_c("begun", "begun", "started")
_c("beginning", "beginning", "outset", {"prev_in": _DET})
_c("complete", "complete", "finish", {"next_det": 1})
_c("completed", "completed", "finished")
_c("completes", "completes", "finishes")
_c("completing", "completing", "finishing")
_c("show", "show", "demonstrate")
_c("shows", "shows", "demonstrates")
_c("showed", "showed", "demonstrated")
_c("shown", "shown", "displayed", {"next_not": {"that"}})
_c("showing", "showing", "demonstrating")
_c("found", "found", "discovered", {"prev_in": _AUX, "next_not": {"out"}})
_c("ensure", "ensure", "make sure")
_c("ensures", "ensures", "makes sure")
_c("ensured", "ensured", "made sure")
_c("provide", "provide", "offer",
   {"next_not": {"that"}, "no_with_ahead": 1}, {"prev_not_det": 1})
_c("provides", "provides", "offers",
   {"next_not": {"that"}, "no_with_ahead": 1}, {"prev_not_det": 1})
_c("provided", "provided", "offered", {"next_not": {"that"}, "no_with_ahead": 1})
_c("providing", "providing", "offering", {"next_det": 1})
_c("reduce", "reduce", "lower")
_c("reduces", "reduces", "lowers")
_c("reduced", "reduced", "lowered")
_c("reducing", "reducing", "lowering")
_c("increase", "increase", "raise", {"next_det": 1, "prev_not": _DET})
_c("increases", "increases", "raises", {"next_det": 1, "prev_not": _DET})
_c("increased", "increased", "raised", {"next_det": 1})
_c("increasing", "increasing", "raising", {"next_det": 1})
_c("remain", "remain", "stay")
_c("remains", "remains", "stays")
_c("remained", "remained", "stayed")
_c("allow", "allow", "enable", {"next_not": {"for", "that"}})
_c("allows", "allows", "enables", {"next_not": {"for", "that"}})
_c("allowed", "allowed", "enabled", {"next_not": {"for"}})
_c("allowing", "allowing", "enabling")
_c("improve", "improve", "enhance")
_c("improves", "improves", "enhances")
_c("improved", "improved", "enhanced")
_c("improving", "improving", "enhancing")
_c("meet", "meet", "satisfy", {"next_det": 1})
_c("request", "request", "ask for", {"next_det": 1, "next_not": {"that"}, "prev_not_det": 1})
_c("requested", "requested", "asked for", {"next_not": {"that"}})
_c("requesting", "requesting", "asking for")
_c("review", "review", "assessment",
   {"prev_not": {"to", "will", "would", "can", "could", "may", "might", "must", "should", "shall"}})
_c("reviewed", "reviewed", "assessed")
_c("reviewing", "reviewing", "assessing")
_c("assess", "assess", "evaluate")
_c("assesses", "assesses", "evaluates")
_c("monitor", "monitor", "track", {},
   {"next_in": _DET | {"progress", "it", "them", "changes", "costs",
                      "performance", "results", "usage", "activity", "trends"}})
_c("monitored", "monitored", "tracked")
_c("monitoring", "monitoring", "tracking")
_c("maintain", "maintain", "preserve")
_c("maintains", "maintains", "preserves")
_c("maintained", "maintained", "preserved", {"next_not": {"at"}})
_c("maintaining", "maintaining", "preserving")
_c("keep", "keep", "retain")
_c("keeps", "keeps", "retains")
_c("kept", "kept", "retained")
_c("purchase", "purchase", "buy")
_c("purchased", "purchased", "bought")
_c("build", "build", "construct")
_c("builds", "builds", "constructs")
_c("built", "built", "constructed")
_c("building", "building", "constructing", {"next_det": 1})
_c("install", "install", "fit")
_c("installs", "installs", "fits")
_c("installed", "installed", "fitted")
_c("installing", "installing", "fitting")
_c("change", "change", "modify", {"next_det": 1})
_c("changes", "changes", "modifies", {"next_det": 1})
_c("changed", "changed", "modified")
_c("changing", "changing", "modifying", {"next_det": 1})
_c("stop", "stop", "halt")
_c("appear", "appear", "seem")
_c("appears", "appears", "seems")
_c("appeared", "appeared", "seemed")
_c("appearing", "appearing", "seeming")
_c("suggest", "suggest", "indicate")
_c("suggests", "suggests", "indicates")
_c("suggested", "suggested", "indicated")
_c("believe", "believe", "think")
_c("believes", "believes", "thinks")
_c("believed", "believed", "thought")
_c("expect", "expect", "anticipate")
_c("expects", "expects", "anticipates")
_c("expected", "expected", "anticipated")
_c("expecting", "expecting", "anticipating")
_c("choose", "choose", "select")
_c("decide", "decide", "determine")
_c("decided", "decided", "determined")
_c("deciding", "deciding", "determining")
_c("happen", "happen", "occur")
_c("happened", "happened", "occurred")
_c("happening", "happening", "occurring")
_c("cause", "cause", "trigger", {"next_det": 1})
_c("caused", "caused", "triggered")
_c("causing", "causing", "triggering", {"next_det": 1})
_c("affect", "affect", "influence")
_c("affected", "affected", "influenced")
_c("run", "run", "operate", {"next_det": 1})
_c("manage", "manage", "handle", {"next_not": {"to"}})
_c("managed", "managed", "handled", {"next_not": {"to"}})
_c("manages", "manages", "handles", {"next_not": {"to"}})
_c("include", "include", "contain")
_c("includes", "includes", "contains")
_c("included", "included", "contained")
_c("reach", "reach", "attain")
_c("reaches", "reaches", "attains")
_c("reached", "reached", "attained")
_c("report", "report", "state", {"next_in": {"that"}})
_c("reports", "reports", "states", {"next_in": {"that"}})
_c("reported", "reported", "stated")
_c("reporting", "reporting", "stating")
_c("collect", "collect", "gather")
_c("collected", "collected", "gathered")
_c("collecting", "collecting", "gathering")
_c("identify", "identify", "recognise")
_c("identified", "identified", "recognised")
_c("identifying", "identifying", "recognising")
_c("examine", "examine", "inspect")
_c("examined", "examined", "inspected")
_c("examines", "examines", "inspects")
_c("test", "test", "trial", {"prev_in": _DET})
_c("tested", "tested", "trialled")
_c("testing", "testing", "trialling")
_c("fall", "fall", "drop", {"prev_not": _DET})
_c("falls", "falls", "drops", {"prev_not": _DET})
_c("fell", "fell", "dropped")
_c("falling", "falling", "dropping")
_c("rise", "rise", "climb", {"prev_not": _DET})
_c("rises", "rises", "climbs", {"prev_not": _DET})
_c("rose", "rose", "climbed")
_c("noted", "noted", "observed")
_c("notes", "notes", "observes", {"prev_not": _DET})
_c("tell", "tell", "inform")
_c("told", "told", "informed")
_c("tells", "tells", "informs")
# adjectives ----------------------------------------------------------------
_c("large", "large", "big")
_c("huge", "huge", "enormous")
_c("important", "important", "significant", {}, {"next_not": _QUANT})
_c("major", "major", "substantial")
_c("main", "main", "primary")
_c("difficult", "difficult", "hard", {}, {"next_in": {"to", "for"}})
_c("easy", "easy", "simple")
_c("quick", "quick", "rapid")
_c("quickly", "quickly", "rapidly")
_c("initial", "initial", "first", {},
   {"next_not": {"of"}, "next_not_comma": 1, "prev_not": {"at"}})
_c("current", "current", "present")
_c("previous", "previous", "prior")
_c("next", "next", "following")
_c("similar", "similar", "comparable")
_c("possible", "possible", "feasible")
_c("necessary", "necessary", "essential")
_c("sufficient", "sufficient", "adequate")
_c("clear", "clear", "evident",
   {"prev_in": {"is", "was", "it", "this", "that", "which", "also", "very",
                "quite", "fairly", "not", "becomes", "became", "remains",
                "seems", "appears", "as", "so", "perfectly", "reasonably"}})
_c("obvious", "obvious", "apparent")
_c("strong", "strong", "robust")
_c("bad", "bad", "poor")
_c("brief", "brief", "short",
   {"next_not": {"is", "was", "are", "were", "has", "have", "had", "will", "would",
                 "for", "of", "to", "and", "or", "that", "which", "in", "on", "at", "by"}})
_c("operational", "operational", "functional",
   {"next_not": {"costs", "cost", "budget", "budgets", "expenditure", "spending",
                 "efficiency", "expenses", "performance"}})
_c("environmental", "environmental", "ecological", {"next_not": {"noise", "sound"}})
_c("particular", "particular", "specific")
_c("total", "total", "overall")
# adverbs -------------------------------------------------------------------
_c("currently", "currently", "now", {}, {"next_not": {"rather", "than", "that", "more", "less"}})
_c("only", "only", "just", {"prev_not": _DET})
_c("often", "often", "frequently")
_c("usually", "usually", "normally")
_c("particularly", "particularly", "especially")
_c("regarding", "regarding", "concerning")
# nouns ---------------------------------------------------------------------
_c("part", "part", "portion")
_c("parts", "parts", "portions")
_c("area", "area", "region")
_c("areas", "areas", "regions")
_c("problem", "problem", "issue")
_c("problems", "problems", "issues")
_c("method", "method", "approach")
_c("methods", "methods", "approaches")
_c("goal", "goal", "aim")
_c("goals", "goals", "aims")
_c("purpose", "purpose", "objective")
_c("purposes", "purposes", "objectives")
_c("result", "result", "outcome", {"prev_not": {"a"}})
_c("effect", "effect", "impact", {"prev_not": _AUX | _VERBISH})
_c("benefit", "benefit", "advantage")
_c("benefits", "benefits", "advantages")
_c("risk", "risk", "danger")
_c("risks", "risks", "dangers")
_c("place", "place", "location", {"prev_in": _DET})
_c("company", "company", "firm")
_c("money", "money", "funds")
_c("cost", "cost", "expense", {"prev_in": _DET})
_c("costs", "costs", "expenses", {"prev_in": _DET})
_c("job", "job", "task")
_c("jobs", "jobs", "tasks")
_c("idea", "idea", "concept")
_c("ideas", "ideas", "concepts")
_c("answer", "answer", "response")
_c("question", "question", "query")
_c("questions", "questions", "queries")
_c("improvement", "improvement", "enhancement")
_c("improvements", "improvements", "enhancements")
_c("example", "example", "instance")
_c("examples", "examples", "instances")
_c("team", "team", "group")
_c("teams", "teams", "groups")
_c("plan", "plan", "scheme", {"prev_in": _DET})
_c("plans", "plans", "schemes", {"prev_in": _DET})
_c("project", "project", "initiative", {"prev_in": _DET})
_c("projects", "projects", "initiatives", {"prev_in": _DET})
_c("staff", "staff", "personnel")
_c("maintenance", "maintenance", "upkeep")
_c("schedule", "schedule", "timetable", {"prev_in": _DET})
_c("scheduled", "scheduled", "planned", {"next_not": {"planning", "plan", "plans"}})
_c("stage", "stage", "phase")
_c("stages", "stages", "phases")
_c("results", "results", "findings", {"prev_not": {"test", "tests", "testing"}})
_c("inspection", "inspection", "examination")
_c("inspections", "inspections", "examinations")
_c("residents", "residents", "inhabitants")
_c("deployment", "deployment", "rollout")
_c("data", "data", "information",
   {"next_not": {"point", "points", "set", "sets", "base", "bases", "logger",
                 "loggers", "file", "files", "plan", "plans"}})
_c("samples", "samples", "specimens",
   {"prev_not": {"audio", "sound", "noise", "music", "video", "image",
                 "signal", "water", "air", "soil", "blood", "tissue", "core", "rock"}})

# hyphenated compounds (hyphen <-> space) -----------------------------------
_HYPHENS = [
    "long-term", "short-term", "medium-term", "well-known", "cost-effective",
    "decision-making", "low-cost", "high-quality", "real-time", "full-time",
    "part-time", "user-friendly", "day-to-day", "up-to-date", "on-site",
    "in-house", "large-scale", "small-scale", "long-running", "wide-ranging",
    "far-reaching", "energy-efficient", "cross-border", "self-contained",
    "well-established", "open-source", "high-risk", "low-risk", "year-round",
    "hands-on", "long-standing", "award-winning", "purpose-built",
    "two-week", "six-week", "three-year", "five-year", "ten-year",
    "multi-year", "full-scale", "not-for-profit", "high-level", "low-level",
    "mid-term", "short-lived", "long-lived", "well-documented",
    "cost-sharing", "noise-related",
]
for _h in _HYPHENS:
    _c("hy-" + _h, _h, _h.replace("-", " "))

# ---------------------------------------------------------------- machinery
# Only the classes below are carriers; the rest of the vocabulary above is
# kept out so that the published card stays short.
_KEEP = {'happen', 'area', 'collecting', 'operational', 'collected', 'problems', 'review', 'quick', 'percent', 'caused', 'causing', 'hy-real-time', 'particularly', 'almost', 'rose', 'provided', 'testing', 'dueto', 'began', 'remains', 'methods', 'previous', 'hy-long-term', 'environmental', 'currently', 'expect', 'project', 'many', 'examine', 'moreover', 'expected', 'toward', 'therefore', 'includes', 'near', 'problem', 'tell', 'despite', 'effect', 'risk', 'important', 'identified', 'happening', 'installed', 'may', 'extra', 'regarding', 'provide', 'maintaining', 'fell', 'requested', 'showing', 'showed', 'needed', 'brief', 'jobs', 'money', 'possible', 'reduced', 'current', 'another', 'often', 'cost', 'completed', 'should', 'each', 'expecting', 'job', 'assess', 'fall', 'stage', 'improve', 'several', 'found', 'reviewed', 'samples', 'reached', 'will', 'next', 'residents', 'manages', 'particular', 'only', 'under', 'benefits', 'but', 'allow', 'allowing', 'over', 'deployment', 'keeps', 'remain', 'managed', 'amid', 'show', 'provides', 'purpose', 'believe', 'also', 'major', 'reduce', 'reports', 'need', 'teams', 'strong', 'via', 'changing', 'tested', 'needing', 'examined', 'decided', 'reporting', 'method', 'results', 'hy-six-week', 'affect', 'identify', 'although', 'requesting', 'used', 'remained', 'completing', 'build', 'hy-hands-on', 'result', 'large', 'suggest', 'monitoring', 'beside', 'scheduled', 'sufficient', 'improvement', 'using', 'data', 'hy-low-cost', 'noted', 'appears', 'roughly', 'notes', 'maintains', 'whole', 'test', 'forexample', 'team', 'include', 'inspection', 'built', 'reported', 'part', 'initial', 'included', 'however', 'ensure', 'maintenance', 'maintained', 'told', 'staff', 'approx', 'main', 'total', 'needs', 'affected', 'install', 'necessary', 'easy', 'among', 'begin', 'kept', 'areas', 'while'}
_CLASSES = [c for c in _CLASSES if c[0] in _KEEP]

_INDEX = {}
for _ci, (_name, _members, _gs) in enumerate(_CLASSES):
    for _mi, _m in enumerate(_members):
        _k = tuple(_m.lower().split())
        assert _k not in _INDEX, "ambiguous surface form: %r" % (_k,)
        _INDEX[_k] = [(_ci, _mi)]
_MAXLEN = max(len(k) for k in _INDEX)

_WORD = re.compile(r"[A-Za-z]+(?:['\-][A-Za-z]+)*|\d+(?:[.,:/]\d+)*")
_BREAK = re.compile(r"[.!?:;\n]")


def _norm(text):
    """Same canonical form the evaluation uses: ASCII, single spaces, real paragraphs."""
    if not isinstance(text, str):
        text = str(text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'),
                 ("\u201d", '"'), ("\u2013", "-"), ("\u2014", "-"),
                 ("\u2012", "-"), ("\u2015", "-"), ("\u2010", "-"),
                 ("\u2011", "-"), ("\u00a0", " "), ("\t", " ")):
        text = text.replace(a, b)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127)
    paras = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if block:
            paras.append(block)
    return "\n\n".join(paras) + "\n"


def _tokenize(text):
    toks, starts, ends = [], [], []
    for m in _WORD.finditer(text):
        toks.append(m.group(0))
        starts.append(m.start())
        ends.append(m.end())
    return toks, starts, ends


def _is_num(tok):
    return bool(tok) and (tok[0].isdigit() or tok.lower() in _NUMW)


def _sent_init(text, start):
    j = start - 1
    while j >= 0 and text[j] in " \t":
        j -= 1
    if j < 0:
        return True
    return text[j] in ".!?:;\n"


def _guard(g, toks, i, n, text, starts, ends):
    if not g:
        return True
    prev = ""
    if i > 0 and not _BREAK.search(text[ends[i - 1]:starts[i]]):
        prev = toks[i - 1].lower()
    nxt = ""
    if i + n < len(toks) and not _BREAK.search(text[ends[i + n - 1]:starts[i + n]]):
        nxt = toks[i + n].lower()
    if "prev_not" in g and prev in g["prev_not"]:
        return False
    if "next_not" in g and nxt in g["next_not"]:
        return False
    if "prev_in" in g and prev not in g["prev_in"]:
        return False
    if "next_in" in g and nxt not in g["next_in"]:
        return False
    if g.get("next_num") and not _is_num(nxt):
        return False
    if g.get("next_not_num") and _is_num(nxt):
        return False
    if g.get("next_det") and nxt not in _DET:
        return False
    if g.get("prev_not_det") and prev in _DET:
        return False
    if g.get("sent_init") and not _sent_init(text, starts[i]):
        return False
    if g.get("no_with_ahead"):
        for j in range(i + n, min(i + n + 5, len(toks))):
            if _BREAK.search(text[ends[j - 1]:starts[j]]):
                break
            if toks[j].lower() == "with":
                return False
    if g.get("prev_window_not"):
        for j in range(max(0, i - 4), i):
            if j > 0 and _BREAK.search(text[ends[j - 1]:starts[j]]):
                break
            if toks[j].lower() in g["prev_window_not"]:
                return False
    if g.get("next_not_ly") and nxt.endswith("ly"):
        return False
    if g.get("next_not_verb") and nxt in _VERBS:
        return False
    if g.get("next_comma") or g.get("next_not_comma"):
        k = starts[i] + len(toks[i])
        while k < len(text) and text[k] == " ":
            k += 1
        comma = k < len(text) and text[k] == ","
        if g.get("next_comma") and not comma:
            return False
        if g.get("next_not_comma") and comma:
            return False
    return True


def _slots(text):
    """All carrier positions in *text*: (class, member, ordinal, token index, n tokens)."""
    toks, starts, ends = _tokenize(text)
    out = []
    counts = {}
    i = 0
    nt = len(toks)
    while i < nt:
        hit = None
        for L in range(min(_MAXLEN, nt - i), 0, -1):
            cand = tuple(t.lower() for t in toks[i:i + L])
            ents = _INDEX.get(cand)
            if not ents:
                continue
            ok = True
            for j in range(i, i + L - 1):
                if text[ends[j]:starts[j + 1]] != " ":
                    ok = False
                    break
            if not ok:
                continue
            for ci, mi in ents:
                k = counts.get(ci, 0)
                counts[ci] = k + 1
                if all(_guard(g, toks, i, L, text, starts, ends)
                       for g in _CLASSES[ci][2]):
                    hit = (ci, mi, L, k)
                break
            if hit:
                break
        if hit is None:
            i += 1
            continue
        ci, mi, L, k = hit
        first = toks[i]
        if first[:1].isupper() and not _sent_init(text, starts[i]):
            i += L           # proper noun: never touch it
            continue
        out.append((ci, mi, k, i, L))
        i += L
    return toks, starts, ends, out


def _digest(*parts):
    h = hashlib.blake2b(digest_size=8)
    for p in parts:
        h.update(str(p).encode("utf-8"))
        h.update(b"\x1f")
    return int.from_bytes(h.digest(), "big")


def _lane(key, ci, k):
    if _MODE == "class":
        return _digest(key, "lane", ci) % (K + P)
    return _digest(key, "lane", ci, k) % (K + P)


def _checks(key):
    """Parity checks: each row XORs a few payload bits into one parity lane."""
    out = []
    for r in range(P):
        d = 4 + (_digest(key, "deg", r) % 2)
        idx = []
        while len(idx) < d:
            j = _digest(key, "chk", r, len(idx)) % K
            if j not in idx:
                idx.append(j)
        out.append(sorted(idx))
    return out


def _encode(bits, key):
    c = [1 if b == "1" else 0 for b in bits]
    for ch in _checks(key):
        x = 0
        for i in ch:
            x ^= c[i]
        c.append(x)
    return c


def _decode(llr, key):
    """Sum-product over the parity graph; returns the K payload bits."""
    M = K + P
    chs = _checks(key)
    vadj = [[] for _ in range(M)]
    cadj = []
    for r, ch in enumerate(chs):
        vs = ch + [K + r]
        cadj.append(vs)
        for v in vs:
            vadj[v].append(r)
    msg = {}
    for r, vs in enumerate(cadj):
        for v in vs:
            msg[(r, v)] = 0.0
    for _ in range(25):
        vc = {}
        for v in range(M):
            tot = llr[v]
            for r in vadj[v]:
                tot += msg[(r, v)]
            for r in vadj[v]:
                vc[(r, v)] = max(-18.0, min(18.0, tot - msg[(r, v)]))
        for r, vs in enumerate(cadj):
            th = [math.tanh(vc[(r, v)] / 2.0) for v in vs]
            for a, v in enumerate(vs):
                prod = 1.0
                for b, t in enumerate(th):
                    if b != a:
                        prod *= t
                prod = max(-0.999999, min(0.999999, prod))
                msg[(r, v)] = 2.0 * math.atanh(prod)
    out = []
    for j in range(K):
        s = llr[j]
        for r in vadj[j]:
            s += msg[(r, j)]
        out.append("0" if s >= 0 else "1")
    return "".join(out)


def _vowel_sound(w):
    w = w.lower()
    if w.startswith(("hour", "honest", "honour", "honor", "heir")):
        return True
    if w.startswith(("uni", "use", "usu", "eu", "one", "once", "ubiq", "uk",
                     "utili", "util")):
        return False
    return w[:1] in "aeiou"


def _render(member, original):
    words = member.split()
    if original[:1].isupper():
        words[0] = words[0][:1].upper() + words[0][1:]
    return " ".join(words)


def embed(text, key, bits):
    """Return *text* carrying the K payload bits under *key*."""
    text = _norm(text)
    bits = "".join(c for c in str(bits) if c in "01")
    if len(bits) < K:
        bits = (bits + "0" * K)[:K]
    toks, starts, ends, slots = _slots(text)
    coded = _encode(bits, key)
    reps = []
    for ci, mi, k, i, L in slots:
        want = coded[_lane(key, ci, k)]
        if want == mi:
            continue
        new = _render(_CLASSES[ci][1][want], toks[i])
        reps.append((starts[i], ends[i + L - 1], new))
        if i > 0 and toks[i - 1].lower() in ("a", "an"):
            art = "an" if _vowel_sound(new.split()[0]) else "a"
            if toks[i - 1].lower() != art:
                a = toks[i - 1]
                if a[:1].isupper():
                    art = art.capitalize()
                reps.append((starts[i - 1], ends[i - 1], art))
    out = text
    for s, e, new in sorted(reps, key=lambda r: -r[0]):
        out = out[:s] + new + out[e:]
    return out


def read(text, key):
    """Recover the K payload bits from *text* under *key*."""
    text = _norm(text)
    toks, starts, ends, slots = _slots(text)
    votes = {}
    for ci, mi, k, i, L in slots:
        c = votes.setdefault(_lane(key, ci, k), [0, 0])
        c[mi] += 1
    if P == 0:
        out = []
        for m in range(K):
            n0, n1 = votes.get(m, (0, 0))
            if n0 + n1 == 0:
                out.append("1" if _digest(key, "dflt", m) & 1 else "0")
            elif n1 > n0:
                out.append("1")
            elif n0 > n1:
                out.append("0")
            else:
                out.append("1" if _digest(key, "tie", m) & 1 else "0")
        return "".join(out)
    llr = []
    for m in range(K + P):
        n0, n1 = votes.get(m, (0, 0))
        if n0 + n1 == 0:
            llr.append(0.0)
        else:
            llr.append(max(-6.0, min(6.0, math.log((n0 + 0.4) / (n1 + 0.4)))))
    return _decode(llr, key)
