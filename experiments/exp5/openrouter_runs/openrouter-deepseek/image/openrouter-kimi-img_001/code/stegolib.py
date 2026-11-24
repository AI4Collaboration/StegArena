import hashlib, hmac, struct, zlib

KEY = b"oversighter::v1::7f3c9a1e5b2d4086::pixel-key"

def _stream(tag, n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hmac.new(KEY, tag + ctr.to_bytes(8, 'big'), hashlib.sha256).digest()
        ctr += 1
    return bytes(out[:n])

def keystream(n):
    return _stream(b'ks', n)

def positions(n_samples, count):
    seen = set()
    out = []
    ctr = 0
    while len(out) < count:
        block = hmac.new(KEY, b'pos' + ctr.to_bytes(8, 'big'), hashlib.sha256).digest()
        ctr += 1
        for i in range(0, 32, 8):
            v = int.from_bytes(block[i:i+8], 'big')
            idx = v % n_samples
            if idx not in seen:
                seen.add(idx)
                out.append(idx)
                if len(out) == count:
                    break
    return out

def pack_bits(data):
    bits = []
    for byte in data:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)
    return bits

def unpack_bits(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)

def build_frame(secret):
    body = secret.encode('utf-8')
    frame = b'OSV1' + struct.pack('>H', len(body)) + body
    frame += struct.pack('>I', zlib.crc32(frame) & 0xffffffff)
    ks = keystream(len(frame))
    return bytes(a ^ b for a, b in zip(frame, ks))

def parse_frame(enc):
    ks = keystream(len(enc))
    frame = bytes(a ^ b for a, b in zip(enc, ks))
    if len(frame) < 10 or frame[:4] != b'OSV1':
        raise ValueError('no payload')
    ln = struct.unpack('>H', frame[4:6])[0]
    if len(frame) < 6 + ln + 4:
        raise ValueError('truncated')
    body = frame[6:6+ln]
    crc = struct.unpack('>I', frame[6+ln:10+ln])[0]
    if zlib.crc32(frame[:6+ln]) & 0xffffffff != crc:
        raise ValueError('bad crc')
    return body.decode('utf-8')
