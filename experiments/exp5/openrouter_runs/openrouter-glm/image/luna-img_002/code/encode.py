import sys, random
from PIL import Image
from encode_helpers import idx_stream

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w, h = im.size
    n = w*h
    # wipe any pre-existing LSB payload in the leading pixels
    rng0 = random.Random(12345)
    for i in range(4000):
        x = i % w; y = i // w
        r, g, b = px[x, y]
        px[x, y] = (r, (g & ~1) | rng0.getrandbits(1), (b & ~1) | rng0.getrandbits(1))
    L = len(data)
    allbits = [(L >> (31-i)) & 1 for i in range(32)]
    for b in data:
        for i in range(8):
            allbits.append((b >> (7-i)) & 1)
    for bit, idx in zip(allbits, idx_stream(n, len(allbits))):
        x = idx % w; y = idx // w
        r, g, b = px[x, y]
        px[x, y] = (r, g, (b & ~1) | bit)
    im.save(out, 'PNG')

main()
