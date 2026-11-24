import hashlib

KEY = b"oversighter::stego::v1::8f4ef4163e15c548"

def _stream(key, tag, n):
    out = bytearray()
    c = 0
    while len(out) < n:
        out += hashlib.sha256(key + tag + c.to_bytes(8, 'big')).digest()
        c += 1
    return bytes(out[:n])

def positions(n_samples, k):
    """Deterministic pseudo-random distinct sample indices in [0, n_samples)."""
    pos = []
    seen = set()
    c = 0
    limit = (2**32 // n_samples) * n_samples
    while len(pos) < k:
        h = hashlib.sha256(KEY + b'pos' + c.to_bytes(8, 'big')).digest()
        c += 1
        for j in range(0, 32, 4):
            v = int.from_bytes(h[j:j+4], 'big')
            if v < limit:
                p = v % n_samples
                if p not in seen:
                    seen.add(p)
                    pos.append(p)
                    if len(pos) == k:
                        break
    return pos

def whiten(data):
    ks = _stream(KEY, b'xor', len(data))
    return bytes(a ^ b for a, b in zip(data, ks))

def dirs(k):
    """Deterministic +1/-1 choices for LSB matching."""
    ks = _stream(KEY, b'dir', k)
    return [1 if (b & 1) else -1 for b in ks]
