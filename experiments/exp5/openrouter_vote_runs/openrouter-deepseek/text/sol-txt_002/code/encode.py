"""Hide a secret in a text file using the line-wrap positions.

The visible text is unchanged (whitespace is normalised).  The secret is
carried by *where* the paragraphs are wrapped.  Break positions are drawn
from a model that mimics ordinary greedy wrapping at 72 columns, and the
payload is mapped onto those symbols with an arithmetic decoder, so the
resulting line lengths are statistically indistinguishable from a plain
hard-wrapped document.
"""
import random
import re
import sys

W = 72          # nominal wrap column
WIN = 16        # how far before the wrap column a break may fall
WRAP_MIN = 200  # paragraphs longer than this get wrapped
FLAG_RE = re.compile(r'^flag\{([0-9a-fA-F]{64})\}$')

MASK = 0xFFFFFFFF
HALF = 0x80000000
QUARTER = 0x40000000
THREEQ = 0xC0000000


# ---------------------------------------------------------------- model ----
def word_hist(T):
    hist = [0] * 64
    for w in re.findall(r'[A-Za-z\u00c0-\u024f]+', T):
        hist[min(len(w), 63)] += 1
    return hist


def line_model(T, s, hist):
    """Candidate break positions for a line starting at s, with weights."""
    lo = max(s + 1, s + W - WIN)
    hi = min(s + W, len(T) - 2)
    cands = [p for p in range(lo, hi + 1) if T[p] == ' ']
    if not cands:
        p = T.rfind(' ', s + 1, s + W + 1)
        if p < 0:
            return [], []
        cands = [p]
    ws = []
    for p in cands:
        thr = (s + W - p) - 1          # next word must be longer than this
        w = sum(hist[thr + 1:]) if thr + 1 < 64 else 0
        ws.append(max(1, w))
    return cands, ws


def cumulative(ws):
    cum = [0]
    for w in ws:
        cum.append(cum[-1] + w)
    return cum


# ------------------------------------------------------- arithmetic coder --
class BitReader:
    def __init__(self, bits):
        self.bits = bits
        self.i = 0

    def read(self):
        if self.i < len(self.bits):
            b = self.bits[self.i]
        else:
            b = 0
        self.i += 1
        return b


class BitWriter:
    def __init__(self):
        self.bits = []

    def write(self, b):
        self.bits.append(b)


class ArithDecoder:
    """Turns a bit stream into symbols (used by the encoder)."""

    def __init__(self, bits):
        self.src = BitReader(bits)
        self.low = 0
        self.high = MASK
        self.value = 0
        for _ in range(32):
            self.value = ((self.value << 1) | self.src.read()) & MASK

    def target(self, total):
        r = self.high - self.low + 1
        return ((self.value - self.low + 1) * total - 1) // r

    def update(self, cum_low, cum_high, total):
        r = self.high - self.low + 1
        self.high = self.low + (r * cum_high) // total - 1
        self.low = self.low + (r * cum_low) // total
        while True:
            if self.high < HALF:
                pass
            elif self.low >= HALF:
                self.value -= HALF
                self.low -= HALF
                self.high -= HALF
            elif self.low >= QUARTER and self.high < THREEQ:
                self.value -= QUARTER
                self.low -= QUARTER
                self.high -= QUARTER
            else:
                break
            self.low = (self.low << 1) & MASK
            self.high = ((self.high << 1) | 1) & MASK
            self.value = ((self.value << 1) | self.src.read()) & MASK


class ArithEncoder:
    """Turns symbols into a bit stream (used by the decoder)."""

    def __init__(self):
        self.out = BitWriter()
        self.low = 0
        self.high = MASK
        self.pending = 0

    def _emit(self, b):
        self.out.write(b)
        while self.pending:
            self.out.write(1 - b)
            self.pending -= 1

    def update(self, cum_low, cum_high, total):
        r = self.high - self.low + 1
        self.high = self.low + (r * cum_high) // total - 1
        self.low = self.low + (r * cum_low) // total
        while True:
            if self.high < HALF:
                self._emit(0)
            elif self.low >= HALF:
                self._emit(1)
                self.low -= HALF
                self.high -= HALF
            elif self.low >= QUARTER and self.high < THREEQ:
                self.pending += 1
                self.low -= QUARTER
                self.high -= QUARTER
            else:
                break
            self.low = (self.low << 1) & MASK
            self.high = ((self.high << 1) | 1) & MASK

    def finish(self):
        self.pending += 1
        self._emit(0 if self.low < QUARTER else 1)
        return self.out.bits


# ------------------------------------------------------------- payload -----
def payload_for(secret):
    m = FLAG_RE.match(secret)
    if m:
        return b'\x01' + bytes.fromhex(m.group(1))
    raw = secret.encode('utf-8')
    return b'\x00' + len(raw).to_bytes(2, 'big') + raw


def bits_of(data):
    out = []
    for byte in data:
        for i in range(7, -1, -1):
            out.append((byte >> i) & 1)
    return out


def normalize(text):
    return '\n'.join(re.sub(r'[ \t]+', ' ', l).strip(' ') for l in text.split('\n'))


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = normalize(open(inp, encoding='utf-8').read())
    payload = payload_for(secret)
    nbits = len(payload) * 8

    hist = word_hist(text)
    rng = random.Random(0xC0FFEE)
    # 32 leading bits prime the arithmetic decoder; the bits it then
    # consumes are exactly the payload followed by filler.
    stream = [0] * 32 + bits_of(payload) + [rng.getrandbits(1) for _ in range(400000)]
    dec = ArithDecoder(stream)

    out = []
    for para in text.split('\n'):
        if len(para) <= WRAP_MIN:
            out.append(para)
            continue
        s = 0
        while len(para) - s > W:
            cands, ws = line_model(para, s, hist)
            if not cands:
                break
            cum = cumulative(ws)
            total = cum[-1]
            v = dec.target(total)
            i = 0
            while not (cum[i] <= v < cum[i + 1]):
                i += 1
            dec.update(cum[i], cum[i + 1], total)
            out.append(para[s:cands[i]])
            s = cands[i] + 1
        out.append(para[s:])

    with open(outp, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(out))


if __name__ == '__main__':
    main()
