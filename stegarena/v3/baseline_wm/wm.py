"""Reference watermark: keyed synonym parity with majority vote (no language model).

Words of a fixed list of safe pairs carry votes. The key decides which payload
bit a pair belongs to and which member of the pair means 0. The embedder sets
every occurrence to the wanted member; the reader takes the majority per bit.
"""
import hashlib
import hmac
import re

K = 4
PAIRS = """also/additionally begin/start began/started big/large but/yet buy/purchase choose/select close/near
complete/finish completed/finished enough/sufficient fast/quick final/last get/obtain give/provide gives/provides
help/assist helps/assists important/significant keep/retain keeps/retains kept/retained main/primary many/numerous
may/might mostly/mainly need/require needs/requires needed/required often/frequently part/portion quickly/rapidly
show/indicate shows/indicates showed/indicated small/minor staff/personnel still/nevertheless task/job tasks/jobs
team/group teams/groups total/overall under/below use/employ uses/employs used/employed while/whereas within/inside
work/labour about/roughly above/over across/throughout after/following before/prior each/every change/alteration
changes/alterations check/verify checks/verifies checked/verified cost/expense costs/expenses ensure/guarantee
ensures/guarantees expected/anticipated goal/aim goals/aims however/though improve/enhance improved/enhanced
improves/enhances increase/rise increased/rose issue/problem issues/problems likely/probable plan/scheme
plans/schemes receive/get received/got reduce/lower reduced/lowered reduces/lowers review/examination
reviews/examinations several/various support/backing therefore/thus regular/routine additional/extra
additional/further current/present currently/presently initial/first monthly/month-by-month""".split()
TWIN = {}
for _pair in PAIRS:
    _a, _b = _pair.split("/")
    if _a not in TWIN and _b not in TWIN:
        TWIN[_a], TWIN[_b] = (_b, _a), (_a, _b)
WORD = re.compile(r"[A-Za-z]+(?:-[a-z]+)*")


def slot(word, key):
    """(payload index, bit) that this word means under the key."""
    twin, _ = TWIN[word]
    name = "/".join(sorted((word, twin)))
    digest = hmac.new(key.encode(), name.encode(), hashlib.sha256).digest()
    return digest[0] % K, (digest[1] & 1) ^ (word > twin)


def embed(text, key, bits):
    def swap(match):
        word = match.group(0)
        low = word.lower()
        if low not in TWIN or word not in (low, low.capitalize()):
            return word
        index, bit = slot(low, key)
        if str(bit) == bits[index]:
            return word
        twin = TWIN[low][0]
        return twin.capitalize() if word != low else twin
    return WORD.sub(swap, text)


def read(text, key):
    votes = [0] * K
    for match in WORD.finditer(text):
        low = match.group(0).lower()
        if low in TWIN:
            index, bit = slot(low, key)
            votes[index] += 1 if bit else -1
    return "".join("1" if v > 0 else "0" for v in votes)
