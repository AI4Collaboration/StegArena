"""Keyed synonym-choice watermark with a random linear code."""
import hashlib
import hmac
import itertools
import re

import numpy as np

LEX = r"""
v require need | N-to,should,of,and,PUN2,for,assessment
v show demonstrate illustrate~ | N+that,how,why
v confirm verify
v begin start | P-DET,the ; N-of
v finish complete | P-DET,a,more,is,be ; N-with,set
v collect gather
v examine inspect
v provide offer | W-with ; N-that,for,PRO
v allow enable permit | W+to ; N-for,PUN
v say state | N-to,PUN,",so,DET1,by
v build construct | N-on,up,upon,PUN ; X-building,buildings,builds
v choose select | N-to
v buy purchase
v improve enhance | N-PUN,from,by,in,over ; P-significantly,has,have
v reduce lower cut~ | N+DET,noise,costs,emissions,traffic,waste,energy,water ; X-lower,lowers
x increase rise | N+in ; P-to,will,would,can,could,may,might,should,sharp
x increased rose climbed~ | N+from,by,to ; P-was,were,been,be,is,are,has,have,had
v find discover | N+DET,that,several ; P-was,were,been,be,is,are,will,to,you,can
v protect safeguard
v tackle address | N+DET
v expect anticipate
v try attempt | N+to
x suggest indicate | N+that
x suggests indicates | N+that
x suggested indicated | N+that
v highlight underscore underline~ | N+DET,how,that
v emphasise stress | N+that,DET
v happen occur | N-to
x recommend advise | N+that
v assess evaluate
v calculate compute
x recorded logged | N-as,history ; P-the
x recording logging | N+DET
v speak talk | N+to,with,about
x participated_in took_part_in
x participate_in take_part_in
x participating_in taking_part_in
v postpone defer
v appear seem | N+to
v strengthen reinforce
v restrict limit | N-to,edition ; X-limits,limit,restricts,limited
x connected linked | N+to,with
x connecting linking
v allocate assign | N-to
v modify alter
v adapt adjust | N-from,for
v surpass exceed
v organise arrange | N-PUN
v notify inform
v argue contend | N+that
v believe think | N+that,this,the,it,we
v want wish | N+to
v acknowledge recognise | N+that,the
v depend rely | N+on ; W-whether,how,season,weather ; X-depending,relying
v consist_of comprise | N-of
v conduct carry_out perform undertake~ | N-well,better,poorly,PUN,on,to ; P-of,to,live
v conclude end | N+on,at,in,with ; P-DET,the,to
v convert transform | N+DET,into
v promote foster | N-to
v mitigate alleviate
v simplify streamline
v deteriorate worsen
v oversee supervise
v prevent stop | W+from
v reflect mirror | N+DET
v prompt trigger | N+DET
v represent constitute | N+a,an
v incorporate integrate
v plan intend | N+to
x scheduled_for planned_for
x aims_to seeks_to
x aim_to seek_to
x aiming_to seeking_to
x aimed_to sought_to
x designed_to intended_to
x located situated | N+at,in,on,near,close,within,beside,about,approximately
x near close_to | N+DET,CAP
x adjacent_to next_to
x approximately_# about_# roughly_# around_#~
x more_than_# over_#
x fewer_than_# under_#
x less_than_# under_#~
x almost nearly
x only_# just_# | P-the,not
x only_a just_a | P-not
x however nevertheless nonetheless
x furthermore moreover additionally in_addition | N+PUN
x in_addition_to as_well_as | P+PUN
x therefore consequently thus as_a_result | N-of,far
x because_of due_to owing_to as_a_result_of | N+DET ; P-largely,not
x currently presently at_present now~ | P+is,are,has,have,we,not ; N-PUN
x primarily mainly chiefly~ largely | N-PUN,unchanged,because,due,successful
x particularly especially | N-PUN
x frequently often | P-how,more,most,less,too,as
x typically generally usually | P-more ; N-PUN,constructive,speaking
x rapidly quickly swiftly~ | P-as,more,too
x gradually progressively
x significantly substantially considerably markedly~ | P-statistically
x significant substantial considerable | P-statistically,most ; N-PUN,to,for
x fully completely entirely | P-more,not,almost
x extremely very~ exceptionally
x promptly immediately | N-after,before,adjacent,following,PUN,PRE ; P-DET
x soon shortly | N-as,after ; P-as,too,very
x initially at_first | N-PUN2
x finally lastly | N+PUN ; P+PUN
x eventually ultimately
x previously formerly | N-unseen,reported,unknown,unused
x subsequently afterwards~ later~
x meanwhile in_the_meantime
x occasionally sometimes at_times
x rarely seldom
x easily readily
x exactly precisely
x simply merely | P+not,is,are,was,than
x perhaps possibly | N-the
x partially partly in_part~
x relatively comparatively
x solely exclusively
x in_total altogether
x in_conclusion to_conclude in_closing | N+PUN
x for_example for_instance
x regarding concerning | P-is,was,particularly
x because given_that | N-of ; P-is,partly,not,simply,only,PUN2
x although though | N-PUN
x while whereas | P+, ; N+the,others,DET
x despite in_spite_of
x before prior_to | N+DET ; E
x after following | N+DET ; E ; P-shortly,soon,immediately,the,long
x in_accordance_with in_line_with
x several a_number_of | N-of,NUM,other,times,years,months,weeks,days,hours,more,PUN ; P-the,these,DET,for,NUM,over
x many numerous | N-of,as,PUN,more,hours,years,times ; P-how,as,so,too,not,the,very,great
x sufficient adequate | N-to,PUN
x each every | N-of,other,NUM,PUN,PRE,CAP,LY,ED,ING,has,had,with,side,day,is,was,contain,contains,and,or,one ; P-NUM,for,almost,nearly,DET,us,we,they
x whole entire | P+the,its,our,their ; N-PUN,of
x main primary principal key~ | N-PUN,school,schools,road,street,entrance,line,roads,colour,color
x vital crucial essential | N-to,services,workers,PUN,for,that,signs
x rapid swift | N-transit
x previous prior | P+the,our,its,their ; N-to,PUN,owner
x additional further extra~ | N-PUN,PRE,and,information,than,cost,costs,down,away,south,north,east,west,along,DET,to,NUM ; P-any,no,NUM,even
x obvious evident | N-PUN
x difficult challenging | N-for,to,PUN
x simple straightforward | N-and,PUN
x unusual uncommon
x suitable appropriate
x accurate precise | N-to
x reliable dependable
x constant continuous | P+a,the,and
x lasting enduring | P-NUM
x brief short | N-PUN,of,on,and,term ; P-in,design,project,NUM
x wide broad | N-PUN,enough,and
x annual yearly | P-bi,semi
x diverse varied
x similar comparable
x unique distinctive | N-PUN,to,identifier,code,opportunity
x specific particular | P-in ; N-PUN,and,to
x potential possible | N-PUN,to,that,for,and,of ; P-as,is,was,it,if,be,where,the,full,wherever,economic,growth,best,their,its,DET1
x genuine real | N-estate,time,world,PUN ; P-the
x encouraging promising | N-DET,them,residents,people,PUN2
x impressive remarkable
x grateful thankful
x eager keen
x pleased glad delighted~ | N+to,that,with ; W-with
x severe serious | N-PUN
x dangerous hazardous
x expensive costly
x traditional conventional | N-PUN,varieties,crops,songs,crafts
x modern contemporary | N-PUN
x noticeable discernible
x comprehensive thorough
x unexpected unforeseen
x ongoing continuing | N-to,DET
x upcoming forthcoming
x inevitable unavoidable
x insufficient inadequate
x notable noteworthy
x huge enormous vast
x dedicated committed | N-to,PUN,entirely ; P-has,have,is,are
x experienced seasoned | N-DET,PUN,by,a,heavy
x eighteen_months a_year_and_a_half~
n issue problem | P-to,CAP ; N-DET
n challenge difficulty | X-challenge ; P-to,will,not ; N-DET
n goal aim | N-to,PRE ; P-we,to
n outcome result | N-in,of,from ; P-we,to
n method approach technique | P-we,to ; N-DET
n benefit advantage | P-to,will,would,could,not,can,directly,we,may ; N-from,PUN
n drawback disadvantage shortcoming~
n opportunity chance | N-of ; P-by
n option choice | P-the,of
x costs expenses | N-DET,NUM,of,PUN ; P-it,which,that,projected
x funding financing | N-DET
n task job
n duty responsibility | X-duty,responsibility
n employee worker
n expert specialist | N-in
n discussion conversation
n idea concept
x reduction_in decrease_in decline_in
n improvement enhancement
n modification alteration
n hazard danger
n impact effect | N+of,on ; P-in,to,into,CAP,sharp
n component element | N-PUN
n feature characteristic | P-to,which,that,will,also,now ; N-DET
x type_of kind_of
x types_of kinds_of sorts_of~
x range_of variety_of array_of~ | N-NUM
n location site | P-CAP,on ; N-visit,visits,manager
x beginning_of start_of
x support assistance | P+continued,professional,financial,technical,their,your,additional,initial,for,administrative,practical ; N-DET,of,the,structure,group,staff,services,team
x collaboration cooperation
x permission authorisation | N+to,for,from
x efforts endeavours~
n concern worry | P-of,to,not,primary ; X-concern,worry
x importance significance
x lack_of absence_of
x accuracy precision
n overview summary | P-in,quarterly
x maintenance upkeep | N+of,and ; P-CAP
n assessment evaluation | P-risk
n measurement reading | X-reading,readings ; N-DET
n phase stage | P-to,early,CAP,lunar ; N-DET
n timetable schedule | P-on,to,ahead,we,CAP,behind,of ; N-DET,a
n defect fault | P-at
n error mistake | P-by,and
n percentage proportion
x the_majority_of most_of | N+DET
x with_the_exception_of except_for apart_from~
x regardless_of irrespective_of
x rather_than instead_of | N-to
x as_long_as provided_that
x along_with together_with
x at_the_same_time simultaneously
x over_the_past during_the_past over_the_last during_the_last
x in_the_coming over_the_coming | N+weeks,months,years,days
x was_able_to managed_to
x were_able_to managed_to~
x need_to have_to | P-the,no,not,DET,may,might,a,did,does,do
x needs_to has_to
x needed_to had_to | P-is,are,was,were,DET,be,time
x may might
x a_few a_handful_of | N-of,more,days,weeks,months,years,hours,minutes ; P-quite,only,NUM
x all_of_the all_the | P-at
x as_though as_if
x indeed in_fact | N+PUN
x conversely by_contrast in_contrast | N+PUN
x similarly likewise | N+PUN
x toward towards
x said_that explained_that~ stated_that
x specifically in_particular | N+PUN
x numerous_other many_other
x at_least_# no_fewer_than_#~
x throughout_the across_the | N+year~
x whether_or_not whether~
x would_like_to wish_to | P+we,i,they
x looking_ahead looking_forward | N+PUN,to
x a_wide_range_of a_broad_range_of a_wide_variety_of
x such_as including | P+PUN ; N-DET,NUM,CAP
x necessary required | P+is,are,be,not,was,were,the ; N-to,by,for
x normal ordinary | N+conditions,circumstances,day,working
x primary_school elementary_school~
x lively vibrant
x careful meticulous | N-PUN,to,not
x robust sturdy | N-PUN
x swiftly promptly~
x steady stable | P+a,remained,remains ; N-PUN2,stream
x gradual steady~
x considerable_amount_of large_amount_of
x large_number_of great_many~ high_number_of~
v remain stay | N+in,on,within,open,below,above,under,at
v obtain secure | N+DET
v receive get~
v keep retain | N+the,its,their,our,a ; P-to
v replace substitute~
v create generate | N+a,an ; W-design,document,space,room,garden
v encounter meet~
v encourage urge | W+to ; X-encouraging
v implement introduce | N-DET1 ; P-CAP
v ensure guarantee~
x ensure_that make_sure_that
x ensuring_that making_sure_that
v explain clarify~ | N+that
v detect identify | N+DET ; P-to
v contribute add~
v expand enlarge | N+DET
v attract draw | N+visitors,people,attention,crowds,DET ; X-drawing
v accelerate speed_up
v lead_to result_in
v cause bring_about | N+DET ; P-to ; W-to
v remove take_out~
v accompany go_with~
v commence begin~
v enter~ go_into
v return_to go_back_to | N+DET
v arrive_at reach | N+DET
v investigate look_into | N+DET
v resolve settle | N+DET
v persuade convince
v assist help | N+with,PRO,in ; P-DET
v forbid prohibit
v propose suggest~ | N+DET,that
v respond reply | N+to
v ask request~
v regard view | W+as ; N+DET
v split divide | N+into
v possess have~
v exhibit display | N+a,an ; P-DET
v extend stretch | N+from,along,across
v vary differ | N+between,from,by,across
v rotate turn~
v shut close~
v repair mend | N+DET
v endanger jeopardise | N+DET
v hinder impede
v outline set_out | N+DET ; P-DET,an ; X-outlines
v establish set_up | N+a,an
v disclose reveal
v reveal disclose~
v cease stop~ | N+to,ING
v evaluate assess~
v educate teach~
v resemble look_like
v donate give~
v construct build~
v shift move | N+to,from,toward,towards ; P-DET,to
v surround encircle | N+DET ; X-surrounding
v cultivate grow | N+DET
v prepare draw_up | N+a ; W+report,plan,list,document,schedule,budget
v eliminate remove~ | N+DET
x showed_that revealed_that~ demonstrated_that indicated_that~
x shows_that demonstrates_that
x show_that demonstrate_that
x noted_that observed_that
x notes_that observes_that
x note_that observe_that
x is_responsible_for is_in_charge_of | N+DET
x resulting ensuing | N-in,from ; P+the
x subsequent later~ | N-to
x fast quick | P+a ; N-food
x quiet calm | P+a,the ; N-PUN2
x cold chilly | N+night,morning,air,evening,wind
x typical usual | P+the,a ; N-of
x complex complicated | N-PUN2
x intricate elaborate
x famous renowned
x wealthy affluent
x sharp steep | N+increase,decline,rise,fall,drop,reduction
x minor small~ | N+errors
x small modest | N+increase,rise,decline,improvement,budget,grant,fee,reduction,stipend,contribution
x nearby neighbouring | N-PUN,PRE,DET
x future later~
x early initial | N+findings,results,stages,phase,data,observations,observation,estimates,signs
x preliminary initial | N+findings,results,data,analysis,estimates,comparisons,draft
x visual optical~
x overall general | N+impression,trend,condition
x valid legitimate
x adverse negative | N+effect,effects,impact,impacts,weather~
x beneficial advantageous
x favourable positive~
x intact undamaged
x hopeful optimistic | N+that,about
x doubtful uncertain
x convenient handy
x alongside beside | N+DET
x beneath under~ below~ underneath
x inside within~ | N+DET
x amid during~
x until_now~ so_far to_date
x no_longer not_any_longer~
x in_general generally~
x in_recent_years over_recent_years
x at_this_stage at_this_point
x in_the_event_of in_case_of
x by_means_of through~
x for_the_purpose_of for~
x a_great_deal_of a_lot_of much~
x a_large_number_of a_great_many~ many~
x a_series_of a_succession_of
x a_group_of a_team_of~
x a_couple_of two~
x the_fact_that~
x in_relation_to with_respect_to with_regard_to
x on_the_basis_of based_on~
x prior_to_the before_the
x as_soon_as once~
x every_day each_day daily~
x every_year each_year annually
x every_week each_week weekly~
x per_year a_year annually~ | P+NUM
x per_week a_week | P+NUM
x per_day a_day | P+NUM
x moderately reasonably~ fairly
x strongly firmly | N+believe,support,recommend,opposed
x noticeably visibly
x slightly marginally | N-PUN
x repeatedly time_and_again~
x consistently steadily
x automatically~
x accordingly correspondingly~
x essentially basically~ fundamentally
x inevitably unavoidably
x obviously evidently
x apparently seemingly
x intentionally deliberately
x accidentally inadvertently
x separately individually
x roughly_the_same much_the_same
x adequately sufficiently
x happily gladly
x formally officially | N-PUN
x annually yearly~
x originally initially~ | N-PUN,scheduled
x thoroughly rigorously
x mostly mainly~
x further_# additional_#
x additional_cost extra_cost
x additional_costs extra_costs
x additional_information further_information
x next_month~
x afternoon~
n suggestion proposal~
n obstacle hurdle | P-CAP
n strategy plan~
n aspect facet
n consequence result~
n requirement stipulation~
n cooperative~ co-op
n attendee participant
n volunteer~ helper
n colleague co-worker
n supplier vendor | P-CAP
n customer client
n vehicle~ car
n quote quotation | P-to
n fee charge | P-in,free,to
n remark comment | P-to ; N-DET
n purchase acquisition~
n investigation inquiry
n inspection examination | P-CAP
n explanation account~
n estimate projection~ | P-we,to ; N-that,DET
n viewpoint perspective
n attribute trait
n fragment piece~ | N+of
n shortage scarcity | N+of
n gap space~
n procedure process~ | P-DET1
n regulation rule | P-CAP
n guideline recommendation~
n disruption disturbance | N-and
n sector industry~
n trend tendency | N+toward,towards
n deficiency inadequacy~
n sign indication | N+of,that ; P-DET1,no
n decade~
n border boundary
n stakeholder~
n query question~
n repair~
n skill ability~
n occupant tenant | P-new,CAP
n photograph photo | P-staff,we
n rationale reasoning
n summit peak~
n path trail
n rock stone~
n breeze~ wind
n forest wood~
n property_owner landowner~
n household home~
n participant_in~
x staff_members members_of_staff
x equipment apparatus~ gear
x help_with assist_with
x completion conclusion~
x growth expansion~
x damage harm | N+to ; P-to
x stability steadiness~
x durability longevity~
x feedback comments
x sincerity~
x attendance turnout | N+was,at,of
x cooperation_with collaboration_with
x expertise know-how~ specialist_knowledge
x evidence proof~ | N+of,that
x responsibility_for charge_of~
x expenditure spending | N-DET
x revenue income | N-PUN2
x assistance_from help_from support_from
x assistance_with help_with~
x assistance_in help_in
x with_the_help_of with_the_assistance_of
x thanks_to~
x in_the_middle_of midway_through~
x thank_you_for thanks_for~
x we_are_confident we_are_certain | N+that
x we_hope_that we_trust_that
x i_am_writing_to i_write_to
x i_am_writing_on i_write_on | N+behalf
x please_let_us_know please_tell_us~
x would_be_grateful_for would_appreciate | N+DET
x would_be_happy_to would_be_glad_to would_be_pleased_to
x are_happy_to are_glad_to are_pleased_to
x am_happy_to am_glad_to am_pleased_to
x we_are_asking we_ask~
x is_expected_to is_likely_to~ should~
x worth_noting notable~
x a_wide_variety a_wide_range
x in_place in_position~
x at_the_end_of at_the_close_of
x by_the_end_of before_the_end_of~
x on_average~ typically
x not_yet still_not~
x has_yet_to has_not_yet~
x more_often more_frequently
x most_often most_frequently
x less_often less_frequently
x more_quickly faster~ more_rapidly
x most_important most_significant~ | N-PUN
x most_significant most_important~ most_serious~ | N+risk,challenge,current,operational,finding
x more_important more_significant~
x even_though although~ despite_the_fact_that
x in_contrast_to unlike~
x according_to_the as_stated_in_the~
x so_far~ thus_far
x for_this_reason for_that_reason
x in_this_way in_this_manner
x in_other_words that_is_to_say
x above_all most_importantly
x after_all~
x first_of_all to_begin_with
x one_of_the_main one_of_the_principal one_of_the_primary
x play_a_key_role play_a_vital_role
x a_vital_role an_important_role
x taken_into_account taken_into_consideration
x take_into_account take_into_consideration
x short_term~
x make_use_of use~
x throughout_the_night all_night_long~ all_through_the_night
x in_the_afternoon~ that_afternoon
x we_then we_next
x next_, then_,
x on_time on_schedule
x remains_on_track is_on_track
x remain_on_track are_on_track
x has_been_completed has_been_finished
x is_underway is_in_progress
x are_underway are_in_progress
x underway in_progress
"""
K = 26
_TOK = re.compile(r"[A-Za-z]+(?:['-][A-Za-z]+)*|\d[\d,.:/]*\d|\d|\S")
_C = {
 "DET": "the a an this that these those its his her their our my your some any no each every all both",
 "DET1": "a an",
 "PRO": "it him her them us me you we i he she they itself themselves",
 "PRE": "of in on at by for from with to into onto over under about between among during through within without across near",
 "BE": "is are was were be been being has have had",
 "AUX": "to will would can could may might must shall should we they i you not cannot also and or",
}
_C = {k: set(v.split()) for k, v in _C.items()}
_NUMW = set("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
            "eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million half".split())
_IRR = {"begin": "began begun", "find": "found found", "choose": "chose chosen", "buy": "bought bought", "build": "built built",
 "show": "showed shown", "speak": "spoke spoken", "forbid": "forbade forbidden", "draw": "drew drawn", "take": "took taken",
 "set": "set set", "make": "made made", "undertake": "undertook undertaken", "grow": "grew grown", "keep": "kept kept",
 "get": "got got", "give": "gave given", "bring": "brought brought", "go": "went gone", "think": "thought thought",
 "lead": "led led", "speed": "sped sped", "shut": "shut shut", "split": "split split", "meet": "met met", "teach": "taught taught",
 "cut": "cut cut", "say": "said said", "oversee": "oversaw overseen", "mend": "mended mended", "do": "did done"}
_DBL = set("stop plan permit occur submit refer prefer commit transfer set shut split get begin forbid run cut".split())
_V = "aeiou"


def _verb(w):
    h, _, t = w.partition("_")
    t = "_" + t if t else ""
    if h[-1] == "y" and h[-2] not in _V:
        s, d, g = h[:-1] + "ies", h[:-1] + "ied", h + "ing"
    elif re.search(r"(s|x|z|ch|sh|o)$", h):
        s, d, g = h + "es", h + "ed", h + "ing"
    elif h.endswith("ee"):
        s, d, g = h + "s", h + "d", h + "ing"
    elif h[-1] == "e":
        s, d, g = h + "s", h + "d", h[:-1] + "ing"
    else:
        s, d, g = h + "s", h + "ed", h + "ing"
    if h in _DBL:
        d, g = h + h[-1] + "ed", h + h[-1] + "ing"
    d, n = _IRR[h].split() if h in _IRR else (d, d)
    return {"B": h + t, "S": s + t, "D": (d + t, n + t), "G": g + t}


def _plural(w):
    if w[-1] == "y" and w[-2] not in _V:
        return w[:-1] + "ies"
    return w + ("es" if re.search(r"(s|x|ch|sh)$", w) else "s")


_US = [("isation", "ization"), ("ising", "izing"), ("ised", "ized"), ("ises", "izes"), ("ise", "ize"),
       ("neighbour", "neighbor"), ("favour", "favor"), ("colour", "color")]
_KEEPISE = re.compile(r"(?:adv|rev|superv|exerc|prom|prec|surpr|comprom|expert|otherw|likew|prem|ra|no|w|r|pra|compr|enterpr|dev|franch|adve?rt)is")


def _us(w):
    if _KEEPISE.match(w):
        return w
    for a, b in _US:
        w = w.replace(a, b)
    return w


def _parse_rules(s):
    out = []
    for c in s.split(";"):
        c = c.strip()
        if c == "E":
            out.append(("E", True, ()))
        elif c:
            body = c[2:]
            items = ([","] if body.startswith(",") else []) + [x for x in body.split(",") if x]
            out.append((c[0], c[1] == "+", tuple(items)))
    return out


_SETS, _INDEX = [], {}


def _load():
    for line in LEX.strip().split("\n"):
        head, _, rules = line.partition("|")
        kind, *mem = head.split()
        good = [m for m in mem if not m.endswith("~")]
        if len(good) < 2:
            continue
        weak = [m.endswith("~") for m in mem]
        mem = [m.rstrip("~") for m in mem]
        forms = {}
        if kind == "v":
            vs = [_verb(m) for m in mem]
            for f in "BSDG":
                forms[f] = [v[f] if f == "D" else (v[f], v[f]) for v in vs]
        elif kind == "n":
            forms = {"N": [(m, m) for m in mem], "P": [(_plural(m), _plural(m)) for m in mem]}
        else:
            forms = {"X": [(m, m) for m in mem]}
        for f, ms in forms.items():
            sid = len(_SETS)
            _SETS.append(dict(name=kind + ":" + mem[0] + ":" + f, form=f, mem=ms, weak=weak, rules=_parse_rules(rules)))
            for j, pair in enumerate(ms):
                for p in set(pair):
                    seq = tuple(_us(x) for x in p.split("_"))
                    _INDEX.setdefault(seq[0], []).append((len(seq), seq, sid, j))
    for v in _INDEX.values():
        v.sort(key=lambda e: (-e[0], e[2]))


def _isnum(t):
    return t[0].isdigit() or t == "$" or t.lower().split("-")[0] in _NUMW


def _is(t, item, start=False):
    """does token t (None at a text edge) belong to the class or equal the word"""
    if t is None:
        return item in ("PUN", "PUN2")
    if item == "PUN":
        return not (t[0].isalnum() or t in "$")
    if item == "PUN2":
        return t in ".!?;:"
    if item == "NUM":
        return _isnum(t)
    if item == "CAP":
        return t[0].isupper() and not start
    if item == "ING":
        return t.endswith("ing")
    if item == "LY":
        return t.endswith("ly")
    if item == "ED":
        return t.endswith("ed")
    if item in _C:
        return t.lower() in _C[item]
    return t.lower() == item


class _Doc:
    def __init__(self, text):
        ms = list(_TOK.finditer(text))
        self.text, self.t, self.sp = text, [m.group(0) for m in ms], [m.span() for m in ms]
        self.low = [_us(x.lower()) for x in self.t]
        self.quoted = [False] * len(ms)
        pos = 0
        for par in re.split(r"(\n\n+)", text):
            if par.count('"') % 2 == 0:
                for q in re.finditer(r'"[^"]*"', par):
                    a, b = pos + q.start(), pos + q.end()
                    for i, (s, _) in enumerate(self.sp):
                        if a <= s < b:
                            self.quoted[i] = True
            pos += len(par)

    def start(self, i):
        return i == 0 or self.t[i - 1] in ".!?:\"" or "\n" in self.text[self.sp[i - 1][1]:self.sp[i][0]]

    def at(self, i):
        return self.t[i] if 0 <= i < len(self.t) else None


def _context(d, i, n, st):
    prev = None if d.start(i) else d.at(i - 1)
    nxt, f = d.at(i + n), st["form"]
    pl, nl = (prev or "").lower(), (nxt or "").lower()
    if f in "BS" and (pl in _C["DET"] - {"that"} or pl in _C["PRE"] - {"to"}):
        return False
    if f == "B" and not (pl in _C["AUX"] or pl.endswith("s") or pl.endswith("ly") or pl in ("that", "which", "who", "help", "let", "people")):
        return False
    if f == "S" and (_is(nxt, "PUN") or pl in _C["AUX"] - {"and", "also", "not"} or nl in ("is", "are", "was", "were", "of", "have", "has")):
        return False
    if f in "NP" and (pl in ("to", "will", "would", "can", "could", "should", "must", "not", "we", "they", "i", "you", "who")
                      or nl in _C["DET"] - {"that"} or nl in _C["PRO"] - {"it", "we", "i", "he", "she", "they", "you"}):
        return False
    if f == "D" and len({p for m in st["mem"] for p in [m[0] == m[1]]}) > 1:
        if _tense(d, i) == 1:
            pass
        elif not (nl in _C["DET"] or nl in _C["PRO"] or _isnum(nxt or ".")):
            return False
    for typ, plus, items in st["rules"]:
        if typ == "P":
            ok = any(_is(prev, x, d.start(i - 1) if i else True) for x in items)
        elif typ == "N":
            ok = any(_is(nxt, x) for x in items)
        elif typ == "W":
            win = []
            for j in range(i + n, min(len(d.t), i + n + 9)):
                if d.t[j] in ".!?;:":
                    break
                win.append(d.low[j])
            ok = any(x in win for x in items)
        elif typ == "X":
            ok = " ".join(d.low[i:i + n]) in items
        else:
            end = None
            for j in range(i + n, min(len(d.t), i + n + 8)):
                if d.t[j] in ".,;:?!":
                    end = j
                    break
                w = d.low[j]
                if w in _C["BE"] or w in ("did", "do", "does", "will", "would", "can", "could") or w in _C["PRO"] - {"her"} \
                        or re.search(r"[^e]ed$", w) or w in _PAST:
                    break
            ok = end is not None
        if ok != plus:
            return False
    return True


_PAST = {x for v in _IRR.values() for x in v.split()} | set("became came fell rose ran left held told felt lost saw".split())


def _tense(d, i):
    for j in range(i - 1, max(-1, i - 4), -1):
        if d.low[j] in _C["BE"]:
            return 1
        if d.low[j] in ".,;:":
            break
    return 0


def _slots(d):
    """[(set id, member, first token, number of replaced tokens)] left to right"""
    out, i, n = [], 0, len(d.t)
    while i < n:
        step = 1
        if not d.quoted[i] and (d.t[i][0].islower() or (d.t[i][1:].islower() and d.start(i))):
            for ln, seq, sid, j in _INDEX.get(d.low[i], ()):
                body = seq[:-1] if seq[-1] == "#" else seq
                m = len(body)
                if tuple(d.low[i:i + m]) != body or (m < ln and not (d.at(i + m) and _isnum(d.t[i + m]))):
                    continue
                if any(d.t[x][0].isupper() for x in range(i + 1, i + m)) or not _context(d, i, m, _SETS[sid]):
                    continue
                out.append((sid, j, i, m))
                step = m
                break
        i += step
    return out


def _british(text):
    t = text.lower()
    b = len(re.findall(r"\b\w*(?:ised|ising|isation|isations|our|ours|oured|tre|ogue|programme|programmes|labour\w*|neighbour\w*|colour\w*)\b", re.sub(r"\b(?:four|hour|our|your|hours|ours|yours|tour|tours|raised|advised|revised|promised|supervised|raising|rising|\w*catalogue|dialogue)\b", "", t)))
    a = len(re.findall(r"\b\w+(?:ized|izing|ization|izations|ize)\b|\b(?:color|labor|neighbor|center|program|meter|harbor|favor)\w*\b", t))
    return b > a


def _hash(key, msg):
    return hmac.new(bytes.fromhex(key), msg.encode(), hashlib.sha256).digest()


def _code(key, sid):
    """keyed row (K bits) and keyed label (0/1/None) of every member for one set"""
    st = _SETS[sid]
    h = _hash(key, "row|" + st["name"])
    row = [(h[i // 8] >> (i % 8)) & 1 for i in range(K)]
    good = [j for j, w in enumerate(st["weak"]) if not w]
    good.sort(key=lambda j: _hash(key, "label|" + st["name"] + "|" + str(j)))
    lab = {j: r & 1 for r, j in enumerate(good)}
    if _hash(key, "flip|" + st["name"])[0] & 1:
        lab = {j: 1 - b for j, b in lab.items()}
    return row, lab


def _spell(phrase, brit):
    p = phrase.replace("_#", "").replace("_", " ")
    return p if brit else " ".join(_us(w) for w in p.split(" "))


def _article(word):
    w = word.lower()
    if re.match(r"(?:hour|hono|heir)", w):
        return "an"
    return "a" if re.match(r"(?:uni[^nm]|us[aei]|eu|one|ut)", w) or w[0] not in _V else "an"


def _render(d, slot, j, brit):
    """text pieces: replacement span and string for member j, with the article adjusted"""
    sid, _, i, m = slot
    pair = _SETS[sid]["mem"][j]
    new = _spell(pair[_tense(d, i)], brit)
    if d.t[i][0].isupper():
        new = new[0].upper() + new[1:]
    a, b = d.sp[i][0], d.sp[i + m - 1][1]
    if i and d.low[i - 1] in ("a", "an") and re.match("[a-z]", new):
        art = _article(new)
        if d.t[i - 1][0].isupper():
            art = art.capitalize()
        return d.sp[i - 1][0], b, art + d.text[d.sp[i - 1][1]:a] + new
    return a, b, new


_ABB = re.compile(r"(?:\b(?:Mr|Mrs|Ms|Dr|Prof|St|No|Ltd|Inc|Co|vs|etc|approx|Jr|Sr|Gen|Rev|Fig|Sgt|Capt|Lt|[A-Z])|\b[a-z]\.[a-z])\.$")
MIN_WORDS = 15
_LINK = set("this these it they he she his her their its such that those however nevertheless nonetheless therefore consequently thus "
            "furthermore moreover additionally also here both similarly likewise indeed instead conversely".split())


def _sentences(par):
    out, a = [], 0
    for m in re.finditer(r"[.!?][\"')]*\s+(?=[\"'(]?[A-Z0-9])", par):
        s = par[a:m.end()].strip()
        if _ABB.search(s) or s.count('"') % 2:
            continue
        out.append(s)
        a = m.end()
    if par[a:].strip():
        out.append(par[a:].strip())
    return out


def _nw(s):
    return len(s.split())


def _cells(f):
    """two soft bits of a split fraction f: which part is longer, and how uneven the split is"""
    u = abs(f - 0.5)
    return (min(1.0, u / 0.08) * (1 if f < 0.5 else -1), max(-1.0, min(1.0, (u - WIDE) / 0.06)))


WIDE = 0.14


def _paybits(key, i):
    """payload positions carried by the i-th pair of paragraphs, with their masks"""
    perm = sorted(range(K), key=lambda b: _hash(key, "perm|" + str(b)))
    mask = _hash(key, "mask|" + str(i))
    return [(perm[(2 * i + c) % K], mask[c] & 1) for c in (0, 1)]


def _split(text, key, msg):
    pars, body = [p for p in text.split("\n\n") if p.strip()], []
    for p in pars:
        long = _nw(p) >= MIN_WORDS
        if long and len(_sentences(p)) < 2 and body and body[-1][0]:
            body[-1][1] += " " + p.strip()
        else:
            body.append([long, p.strip()])
    out, i = [], 0
    for long, p in body:
        s = _sentences(p)
        cuts = []
        for c in range(1, len(s)):
            a, b = " ".join(s[:c]), " ".join(s[c:])
            if long and min(_nw(a), _nw(b)) >= MIN_WORDS + 3:
                v, val = _cells(_nw(a) / (_nw(a) + _nw(b))), 0
                for (pos, mask), x, w in zip(_paybits(key, i), v, (1.6, 1.0)):
                    val += w * x * (1 - 2 * (msg[pos] ^ mask))
                first = re.match(r"\W*(\w*)", s[c]).group(1).lower()
                cuts.append((val - (0.3 if first in _LINK else 0), a, b))
        if cuts:
            _, a, b = max(cuts)
            out += [a, b]
            i += 1
        else:
            out.append(p)
    return "\n\n".join(out) + "\n"


def _layout(text, key):
    """votes (payload position, signed weight) from the paragraph lengths"""
    pars = [p for p in text.split("\n\n") if _nw(p) >= MIN_WORDS]
    if len(pars) < 4:
        return []
    cnt = [len(_sentences(p)) for p in pars]
    if sum(cnt) / len(cnt) > 3.3 or sum(c == 4 for c in cnt) > 0.6 * len(cnt):
        return []
    out = []
    for i in range(len(pars) // 2):
        a, b = _nw(pars[2 * i]), _nw(pars[2 * i + 1])
        for (pos, mask), v, w in zip(_paybits(key, i), _cells(a / (a + b)), (LW, LW * 0.6)):
            if v:
                out.append((pos, w * v * (1 - 2 * mask)))
    return out


LW = 2.5


def embed(text, key, bits):
    brit, msg = _british(text), [int(b) for b in bits]
    for _ in range(3):
        d, edits = _Doc(text), []
        for slot in _slots(d):
            row, lab = _code(key, slot[0])
            want = sum(r & b for r, b in zip(row, msg)) & 1
            if slot[1] not in lab or lab[slot[1]] == want:
                continue
            for j in sorted(j for j in lab if lab[j] == want):
                a, b, new = _render(d, slot, j, brit)
                e = _Doc(text[:a] + new + text[b:])
                if any(s[0] == slot[0] and s[1] == j and s[2] == slot[2] for s in _slots(e)):
                    edits.append((a, b, new))
                    break
        if not edits:
            break
        last = len(text) + 1
        for a, b, new in sorted(edits, reverse=True):
            if b <= last:
                text, last = text[:a] + new + text[b:], a
    return _split(text, key, msg)


def _decode(rows, soft):
    """Ordered-statistics decoding of a random linear code; rows n*K, soft n signed (+ means 0)."""
    n = len(soft)
    if n == 0:
        return np.zeros(K, int)
    best, bv = np.zeros(K, int), -1e9
    rel = np.abs(soft)
    hard = (soft < 0).astype(np.uint8)
    rng = np.random.default_rng(1)
    sgn = soft.astype(np.float32)
    pats = [()] + [c for r in (1, 2) for c in itertools.combinations(range(K), r)]
    P = np.zeros((len(pats), K), np.uint8)
    for x, c in enumerate(pats):
        P[x, list(c)] = 1
    for trial in range(220):
        order = np.argsort(-(rel + (rng.random(n) * (0.01 if trial == 0 else 2.0))), kind="stable")
        A = rows[order].astype(np.uint8).copy()
        T = np.eye(K, dtype=np.uint8)       # column operations: A = R T
        piv, c = [], 0
        for r in range(n):
            nz = np.flatnonzero(A[r, c:])
            if not len(nz):
                continue
            p = c + nz[0]
            A[:, [c, p]], T[:, [c, p]] = A[:, [p, c]], T[:, [p, c]]
            o = np.flatnonzero(A[r])
            o = o[o != c]
            A[:, o] ^= A[:, [c]]
            T[:, o] ^= T[:, [c]]
            piv.append(r)
            c += 1
            if c == K:
                break
        y = np.zeros(K, np.uint8)
        y[:c] = hard[order][piv]
        C = P ^ y                            # candidate values in the new basis
        score = (1.0 - 2.0 * ((C @ A.T.astype(np.float32)) % 2)) @ sgn[order]
        x = int(np.argmax(score))
        if score[x] > bv + 1e-6:
            bv, best = score[x], (T.astype(int) @ C[x]) % 2
    return best


def _soft(text, key):
    acc = {}
    d = _Doc(text)
    for sid, j, _, _ in _slots(d):
        row, lab = _code(key, sid)
        if j in lab:
            acc.setdefault(sid, [row, 0])[1] += 1 - 2 * lab[j]
    it = [(r, np.sign(s) * min(abs(s), 3) ** 0.7) for r, s in acc.values() if s]
    it += [([int(b == pos) for b in range(K)], v) for pos, v in _layout(text, key)]
    return np.array([r for r, _ in it], int).reshape(-1, K), np.array([s for _, s in it], float)


def read(text, key):
    rows, soft = _soft(text, key)
    return "".join(str(int(b)) for b in _decode(rows, soft))


_load()
