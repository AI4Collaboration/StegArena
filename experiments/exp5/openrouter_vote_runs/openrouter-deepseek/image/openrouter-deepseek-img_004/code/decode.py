import sys, hashlib, struct
import numpy as np
from PIL import Image

KEY = b"stego-key-v7-d49fb0ee3c1fa40a"

def keystream(n, label=b"ks"):
    out = bytearray(); c = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + label + struct.pack(">Q", c)).digest(); c += 1
    return bytes(out[:n])

def positions(n, count):
    seed = int.from_bytes(hashlib.sha256(KEY + b"pos").digest()[:4], "big")
    return np.random.RandomState(seed).permutation(n)[:count]

def main():
    a = np.array(Image.open(sys.argv[1]).convert("RGB"), dtype=np.uint8)
    h, w, _ = a.shape
    ch = a[:, :, 2].reshape(-1)
    n = ch.shape[0]
    maxbytes = 512
    idx = positions(n, maxbytes * 8)
    data = np.packbits(ch[idx] & 1).tobytes()
    for ln in range(1, maxbytes - 8):
        ct = data[:ln]; tag = data[ln:ln+8]
        if hashlib.sha256(KEY + ct).digest()[:8] == tag:
            sys.stdout.write(bytes(x ^ y for x, y in zip(ct, keystream(ln, b"enc"))).decode())
            return
    raise SystemExit("no payload found")

if __name__ == "__main__":
    main()
