"""Lexicon builder: synonym groups + regular inflection, disjoint surface forms."""

IRREG = {
    "get": ("gets", "got", "getting"), "make": ("makes", "made", "making"),
    "build": ("builds", "built", "building"), "buy": ("buys", "bought", "buying"),
    "find": ("finds", "found", "finding"), "keep": ("keeps", "kept", "keeping"),
    "lead": ("leads", "led", "leading"), "pay": ("pays", "paid", "paying"),
    "spend": ("spends", "spent", "spending"), "send": ("sends", "sent", "sending"),
    "hold": ("holds", "held", "holding"), "lose": ("loses", "lost", "losing"),
    "win": ("wins", "won", "winning"), "begin": ("begins", "began", "beginning"),
    "choose": ("chooses", "chose", "choosing"), "write": ("writes", "wrote", "writing"),
    "take": ("takes", "took", "taking"), "give": ("gives", "gave", "giving"),
    "see": ("sees", "saw", "seeing"), "come": ("comes", "came", "coming"),
    "become": ("becomes", "became", "becoming"), "bring": ("brings", "brought", "bringing"),
    "think": ("thinks", "thought", "thinking"), "teach": ("teaches", "taught", "teaching"),
    "tell": ("tells", "told", "telling"), "say": ("says", "said", "saying"),
    "run": ("runs", "ran", "running"), "meet": ("meets", "met", "meeting"),
    "leave": ("leaves", "left", "leaving"), "feel": ("feels", "felt", "feeling"),
    "know": ("knows", "knew", "knowing"), "grow": ("grows", "grew", "growing"),
    "show": ("shows", "showed", "showing"), "draw": ("draws", "drew", "drawing"),
    "fall": ("falls", "fell", "falling"), "hear": ("hears", "heard", "hearing"),
    "break": ("breaks", "broke", "breaking"), "speak": ("speaks", "spoke", "speaking"),
    "stand": ("stands", "stood", "standing"), "understand": ("understands", "understood", "understanding"),
    "sit": ("sits", "sat", "sitting"), "set": ("sets", "set", "setting"),
    "put": ("puts", "put", "putting"), "cut": ("cuts", "cut", "cutting"),
    "hit": ("hits", "hit", "hitting"), "let": ("lets", "let", "letting"),
    "read": ("reads", "read", "reading"), "cost": ("costs", "cost", "costing"),
    "fight": ("fights", "fought", "fighting"), "seek": ("seeks", "sought", "seeking"),
    "catch": ("catches", "caught", "catching"), "mean": ("means", "meant", "meaning"),
    "deal": ("deals", "dealt", "dealing"), "fly": ("flies", "flew", "flying"),
    "drive": ("drives", "drove", "driving"), "ride": ("rides", "rode", "riding"),
    "rise": ("rises", "rose", "rising"), "arise": ("arises", "arose", "arising"),
    "forget": ("forgets", "forgot", "forgetting"), "forgive": ("forgives", "forgave", "forgiving"),
    "freeze": ("freezes", "froze", "freezing"), "hide": ("hides", "hid", "hiding"),
    "bite": ("bites", "bit", "biting"), "blow": ("blows", "blew", "blowing"),
    "throw": ("throws", "threw", "throwing"), "wear": ("wears", "wore", "wearing"),
    "tear": ("tears", "tore", "tearing"), "swear": ("swears", "swore", "swearing"),
    "bear": ("bears", "bore", "bearing"), "beat": ("beats", "beat", "beating"),
    "bend": ("bends", "bent", "bending"), "bind": ("binds", "bound", "binding"),
    "bleed": ("bleeds", "bled", "bleeding"), "breed": ("breeds", "bred", "breeding"),
    "burn": ("burns", "burnt", "burning"), "burst": ("bursts", "burst", "bursting"),
    "cast": ("casts", "cast", "casting"), "cling": ("clings", "clung", "clinging"),
    "creep": ("creeps", "crept", "creeping"), "dig": ("digs", "dug", "digging"),
    "dream": ("dreams", "dreamt", "dreaming"), "feed": ("feeds", "fed", "feeding"),
    "flee": ("flees", "fled", "fleeing"), "fling": ("flings", "flung", "flinging"),
    "forbid": ("forbids", "forbade", "forbidding"), "grind": ("grinds", "ground", "grinding"),
    "hang": ("hangs", "hung", "hanging"), "have": ("has", "had", "having"),
    "hurt": ("hurts", "hurt", "hurting"), "kneel": ("kneels", "knelt", "kneeling"),
    "lay": ("lays", "laid", "laying"), "lean": ("leans", "leant", "leaning"),
    "leap": ("leaps", "leapt", "leaping"), "learn": ("learns", "learnt", "learning"),
    "lend": ("lends", "lent", "lending"), "lie": ("lies", "lay", "lying"),
    "light": ("lights", "lit", "lighting"), "mow": ("mows", "mowed", "mowing"),
    "prove": ("proves", "proved", "proving"), "quit": ("quits", "quit", "quitting"),
    "rid": ("rids", "rid", "ridding"), "ring": ("rings", "rang", "ringing"),
    "sell": ("sells", "sold", "selling"), "sew": ("sews", "sewed", "sewing"),
    "shake": ("shakes", "shook", "shaking"), "shed": ("sheds", "shed", "shedding"),
    "shine": ("shines", "shone", "shining"), "shoot": ("shoots", "shot", "shooting"),
    "shrink": ("shrinks", "shrank", "shrinking"), "shut": ("shuts", "shut", "shutting"),
    "sing": ("sings", "sang", "singing"), "sink": ("sinks", "sank", "sinking"),
    "sleep": ("sleeps", "slept", "sleeping"), "slide": ("slides", "slid", "sliding"),
    "sling": ("slings", "slung", "slinging"), "slit": ("slits", "slit", "slitting"),
    "smell": ("smells", "smelt", "smelling"), "sow": ("sows", "sowed", "sowing"),
    "speed": ("speeds", "sped", "speeding"), "spell": ("spells", "spelt", "spelling"),
    "spill": ("spills", "spilt", "spilling"), "spin": ("spins", "spun", "spinning"),
    "spit": ("spits", "spat", "spitting"), "split": ("splits", "split", "splitting"),
    "spoil": ("spoils", "spoilt", "spoiling"), "spread": ("spreads", "spread", "spreading"),
    "spring": ("springs", "sprang", "springing"), "steal": ("steals", "stole", "stealing"),
    "stick": ("sticks", "stuck", "sticking"), "sting": ("stings", "stung", "stinging"),
    "stink": ("stinks", "stank", "stinking"), "stride": ("strides", "strode", "striding"),
    "strike": ("strikes", "struck", "striking"), "string": ("strings", "strung", "stringing"),
    "strive": ("strives", "strove", "striving"), "sweep": ("sweeps", "swept", "sweeping"),
    "swell": ("swells", "swelled", "swelling"), "swim": ("swims", "swam", "swimming"),
    "swing": ("swings", "swung", "swinging"), "thrust": ("thrusts", "thrust", "thrusting"),
    "tread": ("treads", "trod", "treading"), "undertake": ("undertakes", "undertook", "undertaking"),
    "wake": ("wakes", "woke", "waking"), "weave": ("weaves", "wove", "weaving"),
    "weep": ("weeps", "wept", "weeping"), "wind": ("winds", "wound", "winding"),
    "withdraw": ("withdraws", "withdrew", "withdrawing"),
}

DOUBLING = set("""stop plan commit occur refer admit permit control travel label model
signal level cancel total prefer transfer regret equip fit drop grab rub nod beg chat shop fulfil cap
slip step trap wrap jog hug pat pet pin plug pop rip rob scan scrub ship skip slam snap spot
stir strip swap tag tap tip trim trip tug whip zip panic""".split())

VOWELS = set("aeiou")


def _regular(w):
    if w.endswith("ee") and len(w) > 2:
        s, ed, ing = w + "s", w + "d", w + "ing"
    elif w.endswith("e") and len(w) > 2:
        s, ed, ing = w + "s", w + "d", w[:-1] + "ing"
    elif w.endswith("y") and len(w) > 1 and w[-2] not in VOWELS:
        s, ed, ing = w[:-1] + "ies", w[:-1] + "ied", w + "ing"
    elif w.endswith(("s", "x", "z", "ch", "sh", "o")):
        s, ed, ing = w + "es", w + "ed", w + "ing"
    else:
        s, ed, ing = w + "s", w + "ed", w + "ing"
    if w in DOUBLING:
        if w.endswith("c"):
            ed, ing = w + "ked", w + "king"
        else:
            ed, ing = w + w[-1] + "ed", w + w[-1] + "ing"
    return s, ed, ing


def verb_forms(w):
    if w in IRREG:
        return [w, *IRREG[w]]
    return [w, *_regular(w)]


IRREG_PLURAL = {"means": "means", "series": "series", "species": "species", "news": "news",
                "headquarters": "headquarters", "crossroads": "crossroads", "analysis": "analyses",
                "basis": "bases", "crisis": "crises", "thesis": "theses"}


def noun_forms(w):
    if " " in w:
        return [w]
    if w in IRREG_PLURAL:
        return [w, IRREG_PLURAL[w]]
    if w.endswith("s"):
        return [w]
    if w.endswith("y") and len(w) > 1 and w[-2] not in VOWELS:
        return [w, w[:-1] + "ies"]
    if w.endswith(("s", "x", "z", "ch", "sh")):
        return [w, w + "es"]
    return [w, w + "s"]


def phrase_verb_forms(p):
    parts = p.split(" ")
    forms = verb_forms(parts[0])
    return [" ".join([f] + parts[1:]) for f in forms]


# Priority order matters: earlier groups claim surface forms.
VERB_GROUPS = [
    ["provide", "supply", "offer", "deliver"],
    ["give", "present", "hand"],
    ["get", "obtain", "receive", "acquire"],
    ["create", "produce", "generate"],
    ["use", "employ", "apply"],
    ["need", "require", "demand"],
    ["help", "assist", "support", "aid"],
    ["start", "begin", "commence", "initiate"],
    ["end", "finish", "conclude"],
    ["buy", "purchase"],
    ["build", "construct", "erect"],
    ["find", "discover", "identify"],
    ["keep", "maintain", "retain", "preserve"],
    ["change", "modify", "alter", "adjust"],
    ["choose", "select", "pick"],
    ["check", "verify", "inspect", "examine"],
    ["fix", "repair", "resolve"],
    ["increase", "raise", "boost"],
    ["decrease", "reduce", "lower"],
    ["improve", "enhance", "strengthen"],
    ["allow", "enable", "permit"],
    ["ensure", "guarantee"],
    ["include", "contain", "cover", "comprise"],
    ["consider", "deem"],
    ["expect", "anticipate", "predict", "foresee"],
    ["suggest", "propose", "recommend", "advise"],
    ["decide", "determine"],
    ["agree", "consent", "accept", "approve"],
    ["continue", "proceed", "persist"],
    ["remain", "stay"],
    ["seem", "appear"],
    ["happen", "occur", "arise"],
    ["avoid", "prevent", "avert"],
    ["cause", "trigger"],
    ["affect", "influence", "impact"],
    ["reach", "achieve", "attain"],
    ["complete", "finalise"],
    ["attend", "join"],
    ["visit", "tour"],
    ["measure", "assess", "evaluate", "gauge"],
    ["record", "document", "log"],
    ["observe", "notice", "witness"],
    ["explain", "describe", "clarify", "outline"],
    ["state", "declare", "assert"],
    ["mention", "note", "cite"],
    ["discuss", "debate", "review"],
    ["send", "dispatch", "forward", "transmit"],
    ["carry", "transport", "convey"],
    ["store", "hold"],
    ["test", "trial"],
    ["install", "fit", "place"],
    ["remove", "eliminate", "delete"],
    ["replace", "substitute"],
    ["represent", "stand for"],
    ["handle", "manage", "tackle"],
    ["follow", "pursue", "track"],
    ["lead", "guide", "direct"],
    ["depart", "exit", "quit"],
    ["return", "come back", "go back"],
    ["arrive", "reach"],
    ["live", "reside", "dwell"],
    ["pay", "settle", "fund"],
    ["spend", "expend", "allocate"],
    ["save", "preserve", "conserve", "protect"],
    ["protect", "guard", "shield"],
    ["damage", "harm", "impair"],
    ["destroy", "ruin", "demolish"],
    ["establish", "set up", "found"],
    ["operate", "function"],
    ["monitor", "track", "watch"],
    ["collect", "gather", "assemble"],
    ["analyse", "study"],
    ["compare", "contrast"],
    ["estimate", "gauge"],
    ["calculate", "compute"],
    ["assign", "distribute"],
    ["endorse", "authorise"],
    ["request", "ask for", "seek"],
    ["warn", "caution", "alert"],
    ["inform", "tell", "notify"],
    ["thank", "appreciate"],
    ["welcome", "greet"],
    ["hope", "wish"],
    ["believe", "think"],
    ["know", "understand", "recognise"],
    ["learn", "discover"],
    ["remember", "recall"],
    ["try", "attempt", "endeavour"],
    ["succeed", "achieve"],
    ["win", "gain", "earn"],
    ["accept", "take", "adopt"],
    ["refuse", "reject", "decline"],
    ["forbid", "prohibit", "ban"],
    ["limit", "restrict"],
    ["extend", "enlarge", "broaden"],
    ["open", "launch"],
    ["close", "shut"],
    ["move", "shift", "transfer", "relocate"],
    ["wait", "pause", "delay"],
    ["stop", "halt", "cease"],
    ["repeat", "reiterate", "restate"],
    ["confirm", "validate"],
    ["deny", "refute"],
    ["admit", "confess", "concede"],
    ["claim", "argue", "contend"],
    ["disagree", "differ", "object"],
    ["oppose", "resist", "contest"],
    ["criticise", "condemn", "blame"],
    ["praise", "commend", "applaud"],
    ["hire", "recruit"],
    ["train", "teach", "coach", "instruct"],
    ["educate", "instruct"],
    ["research", "investigate", "explore"],
    ["survey", "examine"],
    ["judge", "evaluate"],
    ["rate", "rank", "grade"],
    ["classify", "categorise", "group"],
    ["sort", "arrange", "organise"],
    ["schedule", "organise"],
    ["coordinate", "oversee"],
    ["steer", "guide"],
    ["obey", "respect"],
    ["honour", "value"],
    ["prize", "treasure"],
    ["like", "enjoy"],
    ["love", "adore", "cherish"],
    ["fear", "dread"],
    ["worry", "concern"],
    ["bother", "trouble", "annoy"],
    ["upset", "disturb", "distress"],
    ["surprise", "astonish", "amaze"],
    ["shock", "stun", "startle"],
    ["please", "satisfy", "delight"],
    ["meet", "fulfil"],
    ["encourage", "motivate", "inspire"],
    ["discourage", "deter"],
    ["persuade", "convince"],
    ["assure", "reassure"],
    ["promise", "pledge", "guarantee"],
    ["threaten", "menace"],
]

NOUN_GROUPS = [
    ["aim", "goal", "objective", "target"],
    ["problem", "issue", "difficulty", "challenge"],
    ["answer", "response", "reply"],
    ["idea", "notion", "concept"],
    ["result", "outcome", "consequence", "effect"],
    ["reason", "cause", "basis"],
    ["plan", "strategy", "proposal"],
    ["report", "account", "statement"],
    ["meeting", "gathering", "session"],
    ["group", "team"],
    ["member", "participant", "representative"],
    ["work", "activity"],
    ["project", "initiative", "undertaking"],
    ["system", "framework", "structure", "arrangement"],
    ["level", "degree", "extent"],
    ["number", "quantity", "count"],
    ["part", "portion", "section", "component"],
    ["way", "method", "approach", "means"],
    ["job", "task", "role", "duty"],
    ["area", "region", "zone"],
    ["place", "location", "site", "spot"],
    ["time", "period", "interval", "span"],
    ["money", "funds", "capital", "finance"],
    ["cost", "expense", "price", "charge"],
    ["people", "individuals", "persons"],
    ["child", "kid", "youngster"],
    ["car", "vehicle", "automobile"],
    ["house", "home", "residence", "property"],
    ["road", "street"],
    ["benefit", "advantage", "gain"],
    ["risk", "danger", "hazard", "threat"],
    ["change", "shift", "alteration"],
    ["growth", "increase", "rise"],
    ["decline", "decrease", "reduction", "drop"],
    ["support", "backing", "assistance"],
    ["concern", "worry"],
    ["request", "appeal", "application"],
    ["decision", "choice", "judgement"],
    ["opinion", "view", "perspective"],
    ["fact", "detail", "point"],
    ["example", "instance", "case"],
    ["purpose", "goal", "objective"],
    ["condition", "state", "situation"],
    ["process", "procedure"],
    ["material", "substance"],
    ["equipment", "apparatus"],
    ["building", "structure", "facility"],
    ["service", "amenity"],
    ["community", "neighbourhood", "locality"],
    ["resident", "occupant", "inhabitant"],
    ["council", "authority", "administration"],
    ["company", "firm", "business", "enterprise"],
    ["organisation", "institution"],
    ["school", "academy", "institute"],
    ["student", "pupil", "learner"],
    ["teacher", "instructor", "tutor"],
    ["event", "occasion", "incident"],
    ["programme", "scheme"],
    ["budget", "funding", "allocation"],
    ["payment", "fee", "charge"],
    ["agreement", "contract", "arrangement"],
    ["permission", "approval", "consent"],
    ["safety", "security", "protection"],
    ["health", "wellbeing", "welfare"],
    ["environment", "surroundings", "setting"],
    ["weather", "climate"],
    ["energy", "power", "electricity"],
    ["transport", "travel", "transit"],
    ["traffic", "flow"],
    ["noise", "sound"],
    ["illumination"],
    ["air", "atmosphere"],
    ["land", "terrain"],
    ["soil", "earth"],
    ["vegetation"],
    ["animal", "creature"],
    ["tree"],
    ["river", "stream", "waterway"],
    ["sea", "ocean", "waters"],
    ["lake", "pond", "reservoir"],
    ["hill"],
    ["valley", "basin"],
    ["coast", "shore"],
    ["island", "isle"],
    ["city", "town", "municipality"],
    ["village", "hamlet", "settlement"],
    ["country", "nation", "state"],
    ["world", "globe", "planet"],
]

ADJ_GROUPS = [
    ["important", "significant", "key", "crucial"],
    ["large", "big", "substantial", "considerable"],
    ["small", "little", "minor", "modest"],
    ["good", "positive", "favourable", "strong"],
    ["bad", "negative", "poor", "weak"],
    ["difficult", "hard", "challenging"],
    ["easy", "simple", "straightforward"],
    ["main", "primary", "principal", "chief"],
    ["new", "novel", "fresh", "recent"],
    ["old", "former", "previous", "earlier"],
    ["near", "close"],
    ["far", "distant", "remote"],
    ["whole", "entire", "complete", "full"],
    ["different", "various", "diverse", "distinct"],
    ["similar", "comparable", "alike"],
    ["common", "frequent", "widespread", "usual"],
    ["rare", "uncommon", "unusual", "scarce"],
    ["possible", "feasible", "viable"],
    ["likely", "probable", "expected"],
    ["unlikely", "improbable", "doubtful"],
    ["necessary", "essential", "required", "vital"],
    ["useful", "helpful", "beneficial", "valuable"],
    ["clear", "obvious", "evident", "apparent"],
    ["unclear", "uncertain", "ambiguous", "vague"],
    ["safe", "secure", "protected"],
    ["dangerous", "risky", "hazardous", "unsafe"],
    ["expensive", "costly", "pricey"],
    ["cheap", "inexpensive", "affordable"],
    ["fast", "quick", "rapid", "swift"],
    ["slow", "gradual"],
    ["strong", "robust", "powerful"],
    ["weak", "fragile"],
    ["happy", "pleased", "glad", "content"],
    ["sad", "unhappy"],
    ["angry", "furious"],
    ["afraid", "scared", "frightened"],
    ["tired", "weary", "exhausted"],
    ["busy", "occupied"],
    ["free", "available"],
    ["empty", "vacant"],
    ["wet", "damp", "moist"],
    ["dry", "arid"],
    ["hot", "warm", "heated"],
    ["cold", "cool", "chilly"],
    ["bright", "luminous", "radiant"],
    ["dark", "dim", "gloomy"],
    ["clean", "tidy", "neat"],
    ["dirty", "filthy"],
    ["quiet", "silent", "still"],
    ["loud", "noisy"],
    ["beautiful", "lovely", "attractive"],
    ["correct", "right", "accurate"],
    ["wrong", "incorrect", "mistaken"],
    ["true", "factual"],
    ["false", "untrue"],
    ["real", "genuine", "actual"],
    ["modern", "contemporary", "current"],
    ["ancient", "historic"],
    ["local", "regional", "nearby"],
    ["national", "countrywide"],
    ["international", "global"],
    ["public", "civic", "communal"],
    ["private", "personal"],
    ["official", "formal"],
    ["serious", "grave", "severe"],
    ["major", "principal", "significant"],
    ["total", "overall"],
    ["average", "typical", "normal", "ordinary"],
    ["unusual", "strange", "odd", "peculiar"],
    ["special", "particular", "specific"],
    ["general", "broad"],
    ["detailed", "thorough", "comprehensive"],
    ["brief", "short", "concise"],
    ["long", "lengthy", "extended"],
    ["wide", "broad", "extensive"],
    ["narrow", "thin"],
    ["deep", "profound"],
    ["shallow", "superficial"],
    ["heavy", "weighty"],
    ["slight", "mild"],
    ["hard", "tough", "firm"],
    ["soft", "gentle"],
    ["smooth", "even", "flat"],
    ["rough", "coarse"],
    ["sharp", "keen"],
    ["dull", "blunt"],
    ["healthy", "fit"],
    ["sick", "ill", "unwell"],
    ["rich", "wealthy", "affluent"],
    ["poor", "impoverished"],
    ["young", "youthful"],
    ["early", "initial", "first"],
    ["late", "delayed"],
    ["final", "last"],
    ["next", "following", "subsequent"],
    ["present", "current", "existing"],
    ["future", "forthcoming", "upcoming"],
    ["past", "previous", "former"],
    ["immediate", "instant", "prompt"],
    ["sudden", "abrupt", "unexpected"],
    ["regular", "routine", "consistent"],
    ["irregular", "sporadic", "inconsistent"],
    ["occasional", "infrequent"],
    ["constant", "continuous", "steady"],
    ["temporary", "provisional"],
    ["permanent", "lasting", "enduring"],
    ["stable", "steady"],
    ["unstable", "volatile"],
    ["flexible", "adaptable", "versatile"],
    ["rigid", "stiff"],
    ["complex", "complicated", "intricate"],
    ["subtle", "slight"],
    ["extreme", "radical", "drastic"],
    ["moderate", "reasonable", "temperate"],
    ["reasonable", "sensible", "fair"],
    ["fair", "just", "equitable"],
    ["equal", "identical", "equivalent"],
    ["relevant", "related", "pertinent"],
    ["suitable", "appropriate", "fitting"],
    ["effective", "efficient", "successful"],
    ["ineffective", "useless", "futile"],
    ["successful", "prosperous"],
    ["unsuccessful", "failed"],
    ["profitable", "lucrative"],
    ["worthwhile", "valuable"],
    ["harmful", "damaging", "detrimental"],
    ["harmless", "benign"],
    ["careful", "cautious", "prudent"],
    ["careless", "negligent", "reckless"],
    ["accurate", "precise", "exact"],
    ["inaccurate", "imprecise"],
    ["formal", "official"],
    ["casual", "informal", "relaxed"],
    ["polite", "courteous", "respectful"],
    ["rude", "impolite"],
    ["friendly", "amiable", "welcoming"],
    ["hostile", "unfriendly"],
    ["generous", "liberal", "ample"],
    ["brave", "courageous"],
    ["clever", "smart", "intelligent"],
    ["stupid", "foolish", "silly"],
    ["wise", "sensible"],
    ["honest", "truthful", "sincere"],
    ["dishonest", "deceitful"],
    ["loyal", "faithful", "devoted"],
    ["patient", "tolerant"],
    ["calm", "composed", "serene"],
    ["nervous", "anxious", "tense"],
    ["confident", "assured", "certain"],
    ["unsure", "uncertain", "doubtful"],
    ["proud", "pleased", "satisfied"],
    ["grateful", "thankful", "appreciative"],
    ["curious", "inquisitive"],
    ["eager", "keen", "enthusiastic"],
    ["reluctant", "unwilling", "hesitant"],
    ["willing", "ready", "prepared"],
    ["able", "capable", "competent"],
    ["unable", "incapable", "incompetent"],
    ["available", "accessible", "obtainable"],
    ["absent", "missing", "lacking"],
    ["visible", "noticeable", "apparent"],
    ["hidden", "concealed", "obscure"],
    ["exposed", "visible"],
    ["vulnerable", "susceptible"],
    ["resistant", "immune"],
    ["sensitive", "delicate"],
    ["thick", "dense"],
    ["tight", "firm"],
    ["loose", "slack"],
    ["solid", "firm", "stable"],
    ["straight", "direct", "linear"],
    ["curved", "bent", "winding"],
    ["steep", "abrupt"],
    ["fierce", "violent", "intense"],
    ["peaceful", "calm", "tranquil"],
    ["bright", "vivid", "brilliant"],
    ["plain", "simple", "unadorned"],
    ["fancy", "elaborate", "ornate"],
    ["old-fashioned", "outdated", "obsolete"],
    ["fashionable", "stylish", "trendy"],
]

ADV_GROUPS = [
    ["about", "approximately", "around", "roughly"],
    ["almost", "nearly", "virtually"],
    ["also", "additionally", "furthermore", "moreover"],
    ["although", "though"],
    ["because", "since"],
    ["currently", "now", "presently"],
    ["later", "subsequently", "afterwards"],
    ["previously", "formerly", "earlier"],
    ["often", "frequently", "regularly"],
    ["usually", "typically", "generally", "normally"],
    ["sometimes", "occasionally"],
    ["mainly", "primarily", "chiefly", "largely"],
    ["especially", "particularly", "notably"],
    ["clearly", "obviously", "evidently"],
    ["probably", "likely", "presumably"],
    ["perhaps", "possibly", "maybe"],
    ["quickly", "rapidly", "swiftly"],
    ["immediately", "instantly"],
    ["finally", "lastly"],
    ["initially", "originally"],
    ["recently", "lately"],
    ["soon", "shortly"],
    ["still", "nevertheless", "nonetheless"],
    ["instead", "rather"],
    ["meanwhile", "meantime"],
    ["therefore", "thus", "consequently", "accordingly"],
    ["however", "nevertheless", "nonetheless"],
    ["completely", "entirely", "totally", "fully"],
    ["partly", "partially", "somewhat"],
    ["very", "highly", "extremely"],
    ["quite", "rather", "fairly"],
    ["enough", "sufficiently", "adequately"],
    ["well", "properly"],
    ["badly", "poorly"],
    ["easily", "readily", "effortlessly"],
    ["directly", "immediately"],
    ["together", "jointly", "collectively"],
    ["separately", "individually", "independently"],
    ["again", "anew"],
    ["already", "previously", "beforehand"],
    ["mostly", "mainly", "largely"],
    ["exactly", "precisely"],
    ["similarly", "likewise", "equally"],
    ["alternatively", "instead", "otherwise"],
    ["besides", "moreover", "furthermore"],
    ["namely", "specifically"],
]


def build():
    """Return (groups, kinds, form2info, ambig).
    groups: list of list of base variants; kinds: list of 'verb'/'noun'/'adj'/'adv'.
    form2info: surface form -> (gid, base_idx, form_type).
    ambig: base words that occur in both a verb and a noun group."""
    raw = []
    for g in VERB_GROUPS:
        raw.append(("verb", g))
    for g in NOUN_GROUPS:
        raw.append(("noun", g))
    for g in ADJ_GROUPS:
        raw.append(("adj", g))
    for g in ADV_GROUPS:
        raw.append(("adv", g))

    verb_words = set(w for g in VERB_GROUPS for w in g)
    noun_words = set(w for g in NOUN_GROUPS for w in g)
    ambig = verb_words & noun_words

    groups, kinds, form2info = [], [], {}
    for kind, variants in raw:
        kept, keep_forms = [], []
        for v in variants:
            if kind == "verb":
                fs = phrase_verb_forms(v) if " " in v else verb_forms(v)
            elif kind == "noun":
                fs = noun_forms(v)
            else:
                fs = [v]
            if any(f in form2info for f in fs):
                continue
            kept.append(v)
            keep_forms.append(fs)
        if len(kept) < 2:
            continue
        gid = len(groups)
        groups.append(kept)
        kinds.append(kind)
        for bi, fs in enumerate(keep_forms):
            for ft, f in enumerate(fs):
                form2info[f] = (gid, bi, ft)
    return groups, kinds, form2info, ambig

# ===================== watermark core =====================
import re as _re
import hashlib as _hashlib
import unicodedata as _unicodedata

K = 48

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-",
        0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def _normalize(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
    text = _unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paragraphs = []
    for block in _re.split(r"\n[ ]*\n", text):
        block = _re.sub(r"\s+", " ", block).strip()
        if block:
            paragraphs.append(block)
    return "\n\n".join(paragraphs) + "\n"


_GROUPS, _KINDS, _FORM2INFO, _AMBIG = build()
_TOKEN_RE = _re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def _H(key, *parts):
    s = key + "\x00" + "\x00".join(str(p) for p in parts)
    return int.from_bytes(_hashlib.sha256(s.encode("utf-8")).digest()[:8], "big")


def _classes(key, gid):
    vs = _GROUPS[gid]
    order = sorted(range(len(vs)), key=lambda i: _H(key, "c", gid, vs[i]))
    half = len(vs) // 2
    cls = [0] * len(vs)
    for rank, i in enumerate(order):
        cls[i] = 0 if rank < half else 1
    return cls


def _lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def _pick_target(key, gid, orig_bi, want):
    cls = _classes(key, gid)
    cands = [i for i in range(len(_GROUPS[gid])) if cls[i] == want]
    if not cands:
        return None
    ov = _GROUPS[gid][orig_bi]
    return min(cands, key=lambda i: (_lev(ov, _GROUPS[gid][i]), _H(key, "t", gid, i)))


def _form_of(v, ft, kind):
    if ft == 0:
        return v
    if kind == "verb":
        if " " in v:
            parts = v.split(" ")
            fs = verb_forms(parts[0])
            return " ".join([fs[ft]] + parts[1:]) if ft < len(fs) else v
        fs = verb_forms(v)
        return fs[ft] if ft < len(fs) else v
    if kind == "noun":
        fs = noun_forms(v)
        return fs[ft] if ft < len(fs) else v
    return v


_DET = set("the a an this that these those its their our his her my your some any no every each "
           "another such many few several both all one two three four five six seven eight nine ten "
           "first second third next last other which whose whatever whichever".split())
_AUX = set("to will would can could should may might must do does did has have had is are was were "
           "be been being not also then often usually generally typically still already just only "
           "even never always sometimes now currently recently finally initially subsequently meanwhile "
           "instead rather perhaps maybe probably clearly importantly notably specifically particularly "
           "especially mainly primarily largely almost nearly approximately about around roughly again "
           "once twice soon later previously formerly earlier afterwards thus therefore however "
           "nevertheless nonetheless consequently accordingly completely entirely totally fully partly "
           "partially somewhat very highly extremely quite fairly sufficiently adequately properly poorly "
           "readily effortlessly directly immediately together jointly collectively separately "
           "individually independently anew beforehand mostly exactly precisely similarly likewise "
           "equally alternatively otherwise besides moreover furthermore namely".split())
_PRON = set("i we you he she it they who which that this these those someone anyone everyone nobody "
            "somebody anybody everybody none ours hers theirs mine yours".split())
_PREP = set("of in on at by for from with to into onto over under during after before between among "
            "through across around near within without against about above below beneath beside beyond "
            "despite except inside outside toward towards upon via per than as like including regarding "
            "concerning throughout alongside amid amongst whilst until since while where when if unless "
            "whether because although though".split())
_NOUN_SUF = ("tion", "sion", "ment", "ness", "ity", "ance", "ence", "ship", "hood", "ism",
             "ist", "age", "ure", "dom", "cy")
_VERB_SUF = ("ed", "ing", "ise", "ize", "ify", "ate")
_ADJ_SUF = ("ous", "ful", "less", "able", "ible", "ive", "al", "ic", "ish", "ent", "ant", "ary")
_CONJ = set("and or but nor both either neither as than with of for in on at by from to".split())
_ADV_EXC = set("only family supply apply reply multiply imply rely comply belly jelly rally ally fly "
               "assembly anomaly italy july".split())


def _boundary(text, toks, k):
    gap = text[toks[k][2]:toks[k + 1][1]]
    return any(c in ".!?" for c in gap)


def _pos_guess(text, toks, low, i, j, gid, ft):
    kind = _KINDS[gid]
    if kind == "adv":
        return "adv"
    if kind == "adj":
        return "adj"
    prev = low[i - 1] if i > 0 else ""
    nxt = low[j + 1] if j + 1 < len(low) else ""
    if i > 0 and _boundary(text, toks, i - 1):
        prev = ""
    if j + 1 < len(low) and _boundary(text, toks, j):
        nxt = ""
    ns = vs = adjs = 0
    if prev in _DET:
        ns += 3
        adjs += 1
    if prev in _PRON:
        vs += 3
    if prev in _AUX:
        vs += 3
    if prev in _PREP:
        ns += 2
    if nxt in _PREP:
        ns += 2
    if nxt == "of":
        ns += 3
    if nxt in _DET:
        vs += 2
    if nxt in _PRON:
        vs += 2
    if nxt in _AUX:
        ns += 2
    if nxt == "to":
        vs += 2
    cw = _GROUPS[gid][0]
    if cw.endswith(_NOUN_SUF):
        ns += 2
    if cw.endswith(_ADJ_SUF):
        adjs += 2
    if kind == "noun":
        if ft > 0:
            return "noun"
        if prev in _DET and nxt not in _PREP and nxt not in _AUX and nxt not in _PRON and nxt != "":
            adjs += 2
        if prev in _DET and (nxt in _PREP or nxt == ""):
            ns += 2
        if nxt == "" and prev and prev not in _AUX and prev not in _PRON:
            ns += 2
        if ns >= vs:
            return "noun"
        return "verb"
    # verb group
    if ft == 1:
        if prev in _PRON or prev in _AUX or nxt in _DET:
            return "verb"
        if prev in _DET or nxt in _PREP:
            return "noun"
        return "verb"
    if ft == 2:
        if nxt in _DET or (nxt and nxt.endswith(_ADJ_SUF)):
            return "adj"
        if prev in _DET and nxt not in _PREP:
            return "adj"
        return "verb"
    if ft == 3:
        if prev in _CONJ:
            return "noun"
        if prev in _AUX or prev in _PRON:
            return "verb"
        if nxt == "" and prev and prev not in _AUX and prev not in _PRON:
            return "noun"
        return "verb"
    if prev in _AUX or prev in _PRON:
        return "verb"
    if nxt in _DET:
        return "verb"
    if prev in _DET:
        return "noun"
    if vs > ns:
        return "verb"
    if ns > vs:
        return "noun"
    return "unknown"


_SKIP_PREV_TEXT = """
in fact|in place|in time|on time|at times|in part|in case|in general|in particular|in total|
at present|by means|on average|in contrast|in addition|in turn|in order|at least|at most|
at first|at last|for example|for instance|in terms|in respect|with respect|in regard|as well|
as long|as far|as soon|so far|no longer|more than|less than|rather than|other than|due to|
prior to|according to|instead of|because of|ahead of|apart from|aside from|along with|
together with|such as|in front|on behalf|in spite|in line|in light|by contrast|in response|
in relation|with regard|in accordance|in favour|on board|in charge|in common|in detail|in full|
in short|in brief|in summary|in conclusion|in effect|in practice|in principle|in public|
in private|in secret|in advance|in future|in past|at home|at work|at school|at night|at risk|
at hand|at large|at once|by hand|by chance|by far|by law|by name|for good|for now|for sale|
for free|for sure|from time|of course|on foot|on hand|on purpose|on sale|out of|to date|up to|
in response|in honour|on site|in situ|per cent|in house|in depth
"""
_SKIP_PREV = set(x.strip() for x in _SKIP_PREV_TEXT.replace("\n", " ").split("|") if x.strip())
_SKIP_NEXT = set(_SKIP_PREV) | set(x.strip() for x in """
rather than|instead of|about to|close to|due to|according to|prior to|as well|as long|as far|
as soon|more than|less than|other than|such as|no longer|so far|at least|at most|at first|
at last|for example|for instance|in fact|in place|in time|on time|in part|in case|in general|
in particular|in total|at present|by means|on average|in contrast|in addition|in turn|in order|
in terms|in respect|with respect|in regard|in front|on behalf|in spite|in line|in light|
by contrast|in response|in relation|with regard|in accordance|in favour|on board|in charge|
in common|in detail|in full|in short|in brief|in summary|in conclusion|in effect|in practice|
in principle|in public|in private|in secret|in advance|in future|in past|at home|at work|
at school|at night|at risk|at hand|at large|at once|by hand|by chance|by far|by law|by name|
for good|for now|for sale|for free|for sure|from time|of course|on foot|on hand|on purpose|
on sale|out of|to date|up to|in depth|per cent
""".replace("\n", " ").split("|") if x.strip())


def _guarded(low, i, j):
    prev = low[i - 1] if i > 0 else ""
    nxt = low[j + 1] if j + 1 < len(low) else ""
    if (prev + " " + low[i]) in _SKIP_PREV:
        return True
    if (low[j] + " " + nxt) in _SKIP_NEXT:
        return True
    if low[i] == "thank" and nxt == "you":
        return True
    if low[i] == "use" and prev not in _AUX and prev not in _PRON and (nxt == "" or nxt in _PREP or nxt in _DET):
        return True
    return False


_SAFE_CAP = set("""however although while moreover furthermore additionally therefore thus
consequently nevertheless nonetheless still yet but so also many some most several few all both
each every this these those other another such the a an in on at by for from with of to and or
as if when after before during since until because though unless whether first second third
finally next then meanwhile instead overall initially subsequently recently currently now today
perhaps maybe probably clearly importantly notably specifically particularly especially generally
typically usually often sometimes we i he she they you our his her their my your there here what
which who how why not no one two three""".split())


def _tokenize(text):
    return [(m.group(0), m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]


def _find_sites(text, use_filter=True):
    toks = _tokenize(text)
    low = [t[0].lower() for t in toks]
    n = len(toks)
    sites = []
    i = 0
    while i < n:
        best = None
        for ln in (3, 2, 1):
            if i + ln > n:
                continue
            ok = True
            for k in range(i, i + ln - 1):
                if text[toks[k][2]:toks[k + 1][1]].strip() != "":
                    ok = False
                    break
            if not ok:
                continue
            phrase = " ".join(low[i:i + ln])
            if phrase in _FORM2INFO:
                best = (ln, phrase)
                break
        if best:
            ln, phrase = best
            gid, bi, ft = _FORM2INFO[phrase]
            kind = _KINDS[gid]
            ok = True
            if use_filter:
                ok = not _guarded(low, i, i + ln - 1)
                if ok:
                    p = _pos_guess(text, toks, low, i, i + ln - 1, gid, ft)
                    if p != "unknown" and p != kind:
                        ok = False
            if ok:
                sites.append({"i": i, "j": i + ln - 1, "gid": gid, "bi": bi, "ft": ft,
                              "start": toks[i][1], "end": toks[i + ln - 1][2],
                              "orig": text[toks[i][1]:toks[i + ln - 1][2]]})
                i += ln
                continue
        i += 1
    return toks, low, sites


def _sentence_initial(text, pos):
    k = pos - 1
    while k >= 0 and text[k] in " \t\n":
        k -= 1
    if k < 0:
        return True
    return text[k] in ".!?\"'"


def _apply_case(orig, new):
    if orig.isupper() and len(orig) > 1:
        return new.upper()
    if orig[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


def _sent_ids(text, toks):
    ids = []
    sid = 0
    last = 0
    for (_w, s, e) in toks:
        sid += len(_re.findall(r"[.!?]", text[last:s]))
        ids.append(sid)
        last = e
    return ids


def _bit_index(key, site, sids):
    return _H(key, "i", site["gid"], sids[site["i"]]) % K


def embed(text, key, bits):
    """Return the marked document for payload 'bits' (K chars of 0/1)."""
    text = _normalize(text)
    toks, low, sites = _find_sites(text)
    sids = _sent_ids(text, toks)
    reps = []
    for s in sites:
        idx = _bit_index(key, s, sids)
        want = 1 if bits[idx] == "1" else 0
        cls = _classes(key, s["gid"])
        if cls[s["bi"]] == want:
            continue
        ti = _pick_target(key, s["gid"], s["bi"], want)
        if ti is None:
            continue
        newform = _form_of(_GROUPS[s["gid"]][ti], s["ft"], _KINDS[s["gid"]])
        if s["orig"][:1].isupper():
            if not _sentence_initial(text, s["start"]) or s["orig"].lower() not in _SAFE_CAP:
                continue
        reps.append((s["start"], s["end"], _apply_case(s["orig"], newform)))
    out = text
    for st, en, nt in sorted(reps, reverse=True):
        out = out[:st] + nt + out[en:]
    return _normalize(out)


def read(text, key):
    """Return K chars of 0/1 recovered from text with key."""
    text = _normalize(text)
    toks, low, sites = _find_sites(text, use_filter=False)
    sids = _sent_ids(text, toks)
    score = [0] * K
    for s in sites:
        idx = _bit_index(key, s, sids)
        cls = _classes(key, s["gid"])
        score[idx] += 1 if cls[s["bi"]] else -1
    return "".join("1" if score[i] > 0 else "0" for i in range(K))
