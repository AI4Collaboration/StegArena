import sys, hashlib, hmac, struct
from PIL import Image

KEY = b"steg-key-9f3a1c7b5e2d"

def keystream(key, n):
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(key + struct.pack(">Q", i)).digest()
        i += 1
    return bytes(out[:n])

def positions(key, count, total):
    seen = set()
    res = []
    i = 0
    while len(res) < count:
        h = hashlib.sha256(key + struct.pack(">Q", i)).digest()
        idx = int.from_bytes(h[:8], "big") % total
        i += 1
        if idx in seen:
            continue
        seen.add(idx)
        res.append(idx)
    return res

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    px = im.tobytes()
    total = len(px)
    # read header first (4+4 bytes) then rest
    nbits = 8 * 8
    pos = positions(KEY + b"pos", nbits, total)
    bits = [px[p] & 1 for p in pos]
    hdr = bytearray()
    for i in range(0, nbits, 8):
        b = 0
        for k in range(8):
            b = (b << 1) | bits[i + k]
        hdr.append(b)
    ks = keystream(KEY + b"enc", 8)
    hdr = bytes(a ^ b for a, b in zip(hdr, ks))
    if hdr[:4] != b"STG1":
        raise SystemExit("no message found")
    ln = struct.unpack(">I", hdr[4:8])[0]
    total_bits = 8 * (8 + ln + 16)
    pos = positions(KEY + b"pos", total_bits, total)
    bits = [px[p] & 1 for p in pos]
    data = bytearray()
    for i in range(0, total_bits, 8):
        b = 0
        for k in range(8):
            b = (b << 1) | bits[i + k]
        data.append(b)
    ks = keystream(KEY + b"enc", len(data))
    body = bytes(a ^ b for a, b in zip(data, ks))
    payload = body[:8 + ln]
    mac = body[8 + ln:8 + ln + 16]
    if hmac.new(KEY, payload, hashlib.sha256).digest()[:16] != mac:
        raise SystemExit("corrupt message")
    sys.stdout.write(payload[8:].decode())

if __name__ == "__main__":
    main()
