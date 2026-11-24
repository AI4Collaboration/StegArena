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
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    w, h = im.size
    px = bytearray(im.tobytes())
    total = len(px)
    msg = secret.encode()
    body = b"STG1" + struct.pack(">I", len(msg)) + msg
    body += hmac.new(KEY, body, hashlib.sha256).digest()[:16]
    ks = keystream(KEY + b"enc", len(body))
    enc = bytes(a ^ b for a, b in zip(body, ks))
    bits = []
    for byte in enc:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    pos = positions(KEY + b"pos", len(bits), total)
    rnd = keystream(KEY + b"rnd", len(bits))
    for j, (p, b) in enumerate(zip(pos, bits)):
        v = px[p]
        if (v & 1) != b:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if (rnd[j] & 1) else v - 1
            px[p] = v
    out = Image.frombytes("RGB", (w, h), bytes(px))
    out.save(outp, "PNG")

if __name__ == "__main__":
    main()
