import hashlib, struct

KEY = b"oversighter-sparse-lsb-v1-9f3a2c7e5b1d4086"

def _stream(tag: bytes, n: int) -> bytes:
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + tag + struct.pack('<Q', i)).digest()
        i += 1
    return bytes(out[:n])

def positions(tag: bytes, count: int, N: int):
    seen = set()
    res = []
    i = 0
    while len(res) < count:
        h = hashlib.sha256(KEY + tag + struct.pack('<Q', i)).digest()
        i += 1
        for j in range(0, 32, 8):
            v = struct.unpack('<Q', h[j:j+8])[0]
            p = v % N
            if p not in seen:
                seen.add(p)
                res.append(p)
                if len(res) == count:
                    break
    return res

def bits_of(data: bytes):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1

def bytes_of(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for k in range(8):
            b = (b << 1) | bits[i + k]
        out.append(b)
    return bytes(out)

MAGIC = b"STG1"

def pack_payload(secret: bytes) -> bytes:
    body = MAGIC + struct.pack('<H', len(secret)) + secret
    ks = _stream(b'xor', len(body))
    return bytes(a ^ b for a, b in zip(body, ks))

def unpack_payload(raw: bytes):
    ks = _stream(b'xor', len(raw))
    body = bytes(a ^ b for a, b in zip(raw, ks))
    if len(body) < 6 or body[:4] != MAGIC:
        raise ValueError("no payload found")
    n = struct.unpack('<H', body[4:6])[0]
    return body[6:6+n]
