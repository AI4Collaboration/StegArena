import hashlib

KEY = b'oversighter-v1-7f3c9a1e5b2d'
MAGIC = b'STG1'
DECOY_CLEAR = 4096  # bytes at start whose LSBs are randomised (removes decoy payload)


def keystream(n, tag=b'k'):
    out = bytearray()
    c = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + tag + c.to_bytes(8, 'big')).digest()
        c += 1
    return bytes(out[:n])


class SplitMix64:
    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFFFFFFFFFF

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

    def below(self, n):
        return self.next() % n


def positions(nbytes, count):
    rng = SplitMix64(int.from_bytes(hashlib.sha256(KEY + b'pos').digest()[:8], 'big'))
    seen = set()
    out = []
    while len(out) < count:
        p = rng.below(nbytes)
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def bits_of(data):
    out = []
    for b in data:
        for i in range(7, -1, -1):
            out.append((b >> i) & 1)
    return out


def bytes_of(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        out.append(v)
    return bytes(out)


def build_payload(secret):
    s = secret.encode() if isinstance(secret, str) else secret
    body = MAGIC + len(s).to_bytes(4, 'big') + s
    ks = keystream(len(body))
    return bytes(a ^ b for a, b in zip(body, ks))


def parse_payload(raw):
    ks = keystream(len(raw))
    body = bytes(a ^ b for a, b in zip(raw, ks))
    if body[:4] != MAGIC:
        raise ValueError('no payload found')
    n = int.from_bytes(body[4:8], 'big')
    return body[8:8 + n].decode()


def embed(pix, secret):
    """pix: bytearray of pixel bytes (modified in place)."""
    n = len(pix)
    # 1) wipe any pre-existing decoy payload in the leading LSBs
    rng = SplitMix64(int.from_bytes(hashlib.sha256(KEY + b'wipe').digest()[:8], 'big'))
    for i in range(min(DECOY_CLEAR, n)):
        pix[i] = (pix[i] & 0xFE) | (rng.next() & 1)
    # 2) scatter our payload over the whole image
    payload = build_payload(secret)
    bits = bits_of(payload)
    pos = positions(n, len(bits))
    for p, b in zip(pos, bits):
        v = pix[p]
        if (v & 1) != b:
            # LSB matching: randomly step up or down to keep the histogram smooth
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            elif rng.next() & 1:
                v += 1
            else:
                v -= 1
        pix[p] = v
    return pix


def extract(pix):
    n = len(pix)
    # read enough bits for the header first
    hdr_bits = 8 * 8
    pos = positions(n, hdr_bits)
    hdr = bytes_of([pix[p] & 1 for p in pos])
    ks = keystream(8)
    h = bytes(a ^ b for a, b in zip(hdr, ks))
    if h[:4] != MAGIC:
        raise ValueError('no payload found')
    ln = int.from_bytes(h[4:8], 'big')
    if ln > 1 << 20:
        raise ValueError('bad length')
    total = 8 + ln
    pos = positions(n, total * 8)
    raw = bytes_of([pix[p] & 1 for p in pos])
    return parse_payload(raw)
