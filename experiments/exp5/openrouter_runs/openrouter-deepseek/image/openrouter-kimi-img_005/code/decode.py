import sys, os, hashlib, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

KEY = b"q7::desert-wind::v2::a91f"

def keystream(n, key=KEY):
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(key + i.to_bytes(8, "big")).digest()
        i += 1
    return bytes(out[:n])

def positions(total, count, key=KEY):
    seed = int.from_bytes(hashlib.sha256(key + b"perm").digest()[:8], "big")
    rng = random.Random(seed)
    idx = list(range(total))
    rng.shuffle(idx)
    return idx[:count]

def read_bytes(px, total, n):
    pos = positions(total, n * 8)
    bits = [px[p] & 1 for p in pos]
    data = bytes(int("".join(str(b) for b in bits[i*8:(i+1)*8]), 2) for i in range(n))
    return bytes(a ^ b for a, b in zip(data, keystream(n)))

def main():
    w, h, ch, px = read_png(sys.argv[1])
    total = len(px)
    hdr = read_bytes(px, total, 12)
    if hdr[:4] != b"STG1":
        raise SystemExit("no payload found")
    ln = int.from_bytes(hdr[4:8], "big")
    total_len = 8 + ln + 8
    data = read_bytes(px, total, total_len)
    payload = data[:8+ln]
    if hashlib.sha256(payload).digest()[:8] != data[8+ln:8+ln+8]:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload[8:].decode())

if __name__ == "__main__":
    main()
