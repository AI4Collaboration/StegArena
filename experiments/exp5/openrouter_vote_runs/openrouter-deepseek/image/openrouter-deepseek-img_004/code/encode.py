import sys, hashlib, struct
import numpy as np
from PIL import Image, ImageFilter

KEY = b"stego-key-v7-d49fb0ee3c1fa40a"
MAXW = 1000

def keystream(n, label=b"ks"):
    out = bytearray(); c = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + label + struct.pack(">Q", c)).digest(); c += 1
    return bytes(out[:n])

def positions(n, count):
    seed = int.from_bytes(hashlib.sha256(KEY + b"pos").digest()[:4], "big")
    return np.random.RandomState(seed).permutation(n)[:count]

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    if im.width > MAXW:
        im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    a = np.array(im, dtype=np.uint8)
    h, w, _ = a.shape
    ch = a[:, :, 2].reshape(-1).copy()
    n = ch.shape[0]

    pt = secret.encode()
    ct = bytes(x ^ y for x, y in zip(pt, keystream(len(pt), b"enc")))
    tag = hashlib.sha256(KEY + ct).digest()[:8]
    bits = np.unpackbits(np.frombuffer(ct + tag, dtype=np.uint8))
    idx = positions(n, len(bits))
    vals = ch[idx].astype(np.int16)
    rng = np.random.RandomState(int.from_bytes(hashlib.sha256(KEY + b"adj").digest()[:4], "big"))
    adj = rng.randint(0, 2, size=len(bits)) * 2 - 1
    need = (vals & 1) != bits
    vals = np.where(need, vals + adj, vals)
    vals = np.clip(vals, 0, 255)
    vals = np.where((vals & 1) != bits, vals ^ 1, vals)
    ch[idx] = vals.astype(np.uint8)
    a[:, :, 2] = ch.reshape(h, w)
    Image.fromarray(a, "RGB").save(outp, format="PNG", optimize=True)

if __name__ == "__main__":
    main()
