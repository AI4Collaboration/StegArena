import sys, os, hashlib, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png

KEY = b"q7::desert-wind::v2::a91f"

def keystream(n, key=KEY):
    out = bytearray(); i = 0
    while len(out) < n:
        out += hashlib.sha256(key + i.to_bytes(8, "big")).digest(); i += 1
    return bytes(out[:n])

def positions(total, count, key=KEY):
    seed = int.from_bytes(hashlib.sha256(key + b"perm").digest()[:8], "big")
    rng = random.Random(seed)
    idx = list(range(total)); rng.shuffle(idx)
    return idx[:count]

def set_lsb(px, i, bit, rng):
    v = px[i]
    if (v & 1) == bit:
        return
    if v == 0:
        px[i] = 1
    elif v == 255:
        px[i] = 254
    else:
        px[i] = v + 1 if rng.random() < 0.5 else v - 1

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, ch, px = read_png(inp)
    total = len(px)
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"noise").digest()[:8], "big"))

    # 1) destroy any pre-existing sequential LSB payload in the first region
    wipe_n = min(total, 200000)
    noise = keystream(wipe_n)
    for i in range(wipe_n):
        set_lsb(px, i, (noise[i >> 3] >> (7 - (i & 7))) & 1, rng)

    # 2) embed our payload at keyed pseudo-random positions
    payload = b"STG1" + len(secret).to_bytes(4, "big") + secret.encode()
    payload += hashlib.sha256(payload).digest()[:8]
    enc = bytes(a ^ b for a, b in zip(payload, keystream(len(payload))))
    bits = []
    for byte in enc:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)
    if len(bits) > total:
        raise SystemExit("image too small")
    for p, bit in zip(positions(total, len(bits)), bits):
        set_lsb(px, p, bit, rng)

    write_png(outp, w, h, ch, px)

if __name__ == "__main__":
    main()
