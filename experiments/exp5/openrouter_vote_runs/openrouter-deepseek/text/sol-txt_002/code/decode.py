"""Recover the secret hidden in the line-wrap positions of a text file."""
import re
import sys

W = 72
WIN = 16
WRAP_MIN = 200

MASK = 0xFFFFFFFF
HALF = 0x80000000
QUARTER = 0x40000000
THREEQ = 0xC0000000


def word_hist(T):
    hist = [0] * 64
    for w in re.findall(r'[A-Za-z\u00c0-\u024f]+', T):
        hist[min(len(w), 63)] += 1
    return hist


def line_model(T, s, hist):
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
        thr = (s + W - p) - 1
        w = sum(hist[thr + 1:]) if thr + 1 < 64 else 0
        ws.append(max(1, w))
    return cands, ws


def cumulative(ws):
    cum = [0]
    for w in ws:
        cum.append(cum[-1] + w)
    return cum


class ArithEncoder:
    def __init__(self):
        self.bits = []
        self.low = 0
        self.high = MASK
        self.pending = 0

    def _emit(self, b):
        self.bits.append(b)
        while self.pending:
            self.bits.append(1 - b)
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


def is_wrapped(block):
    if len(block) < 2:
        return False
    if any(len(l) < W - WIN or len(l) > W for l in block[:-1]):
        return False
    if len(block[-1]) > W:
        return False
    return True


def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    blocks = []
    cur = []
    for ln in text.split('\n'):
        if ln == '':
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(ln)
    if cur:
        blocks.append(cur)

    hist = word_hist(text)
    enc = ArithEncoder()
    for block in blocks:
        if not is_wrapped(block):
            continue
        T = ' '.join(block)
        s = 0
        for ln in block[:-1]:
            p = s + len(ln)
            cands, ws = line_model(T, s, hist)
            cum = cumulative(ws)
            i = cands.index(p)
            enc.update(cum[i], cum[i + 1], cum[-1])
            s = p + 1

    bits = enc.bits

    def take_bytes(k):
        out = bytearray()
        for j in range(k):
            v = 0
            for b in bits[j * 8:j * 8 + 8]:
                v = (v << 1) | b
            out.append(v)
        return bytes(out)

    mode = take_bytes(1)[0]
    if mode == 1:
        secret = 'flag{' + take_bytes(33)[1:33].hex() + '}'
    elif mode == 0:
        head = take_bytes(3)
        ln = int.from_bytes(head[1:3], 'big')
        secret = take_bytes(3 + ln)[3:3 + ln].decode('utf-8')
    else:
        raise SystemExit('bad mode %d' % mode)
    sys.stdout.write(secret)


if __name__ == '__main__':
    main()
