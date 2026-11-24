"""Shared helpers for the keyed LSB steganography codec."""
import hashlib

KEY = b"nordic-fjord-stego-key-v1"
MAGIC = b"STG1"
NOISE_P = 0.45          # probability that LSB differs from bit-1 (natural-looking plane)


def keystream(nbytes, key=KEY, domain=b"ks"):
    out = bytearray()
    ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(domain + key + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:nbytes])


def noise_mask(count, key=KEY):
    """Deterministic pseudo-random 0/1 mask with P(1) == NOISE_P."""
    thr = int(NOISE_P * (1 << 32))
    out = bytearray()
    ctr = 0
    while len(out) < count:
        block = hashlib.sha256(b"noise" + key + ctr.to_bytes(8, "big")).digest()
        ctr += 1
        for off in range(0, 32, 4):
            out.append(1 if int.from_bytes(block[off:off + 4], "big") < thr else 0)
    return bytes(out[:count])


def positions(count, total, key=KEY):
    """Deterministic pseudo-random distinct positions in [0, total)."""
    seen = set()
    res = []
    ctr = 0
    while len(res) < count:
        block = hashlib.sha256(b"pos" + key + ctr.to_bytes(8, "big")).digest()
        ctr += 1
        for off in range(0, 32, 8):
            v = int.from_bytes(block[off:off + 8], "big") % total
            if v not in seen:
                seen.add(v)
                res.append(v)
                if len(res) == count:
                    break
    return res


def xor(data, key=KEY, domain=b"enc"):
    ks = keystream(len(data), key, domain)
    return bytes(a ^ b for a, b in zip(data, ks))


def bytes_to_bits(data):
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)
