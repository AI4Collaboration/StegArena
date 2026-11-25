import sys, random
from PIL import Image

MAXLEN = 1024

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    w, h = im.size
    px = im.load()
    data = secret.encode("utf-8")
    assert len(data) <= MAXLEN
    payload = len(data).to_bytes(4, "big") + data
    bits = [int(b) for byte in payload for b in format(byte, "08b")]
    n = w*h
    rng = random.Random(0xC0FFEE)
    positions = rng.sample(range(n), 32 + 8*MAXLEN)
    chans = [rng.randrange(3) for _ in positions]
    for bit, pos, c in zip(bits, positions, chans):
        x, y = pos % w, pos // w
        r, g, b = px[x, y]
        if c == 0: r = (r & ~1) | bit
        elif c == 1: g = (g & ~1) | bit
        else: b = (b & ~1) | bit
        px[x, y] = (r, g, b)
    im.save(outp, "PNG")

main()
