import hashlib, struct, zlib

KEY = b"cherry-blossom-2024-key-9f3a"

def _stream(key, n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + struct.pack(">Q", ctr)).digest()
        ctr += 1
    return bytes(out[:n])

def positions(key, nbits, nslots):
    """Deterministic unique slot indices."""
    pos = []
    seen = set()
    ctr = 0
    while len(pos) < nbits:
        block = hashlib.sha256(key + b"pos" + struct.pack(">Q", ctr)).digest()
        ctr += 1
        for j in range(0, 32, 8):
            v = struct.unpack(">Q", block[j:j+8])[0]
            s = v % nslots
            if s not in seen:
                seen.add(s)
                pos.append(s)
                if len(pos) == nbits:
                    break
    return pos

def build_payload(secret: bytes) -> bytes:
    body = b"STG1" + struct.pack(">I", len(secret)) + secret
    return body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

def parse_payload(data: bytes):
    if len(data) < 12 or data[:4] != b"STG1":
        return None
    n = struct.unpack(">I", data[4:8])[0]
    if len(data) < 12 + n:
        return None
    body = data[:8+n]
    crc = struct.unpack(">I", data[8+n:12+n])[0]
    if crc != (zlib.crc32(body) & 0xFFFFFFFF):
        return None
    return body[8:8+n]
