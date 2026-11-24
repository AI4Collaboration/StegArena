import sys, hashlib
from PIL import Image

def keystream(n, seed):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + ctr.to_bytes(4,'big')).digest()
        ctr += 1
    return bytes(out[:n])

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    seed = b'stego-seed-v1'
    ks = keystream(len(data)+4, seed)
    payload = bytes(a^b for a,b in zip((len(data).to_bytes(4,'big')+data), ks))
    bits = []
    for byte in payload:
        for i in range(7,-1,-1):
            bits.append((byte>>i)&1)
    im = Image.open(inp).convert('RGB')
    px = im.load(); w,h = im.size
    total = w*h
    # PRNG positions (deterministic LCG)
    pos = []
    x = 123456789
    used = set()
    while len(pos) < len(bits):
        x = (x*6364136223846793005 + 1442695040888963407) % (1<<64)
        p = x % total
        if p not in used:
            used.add(p); pos.append(p)
    for bit, p in zip(bits, pos):
        xx, yy = p % w, p // w
        r,g,b = px[xx,yy]
        px[xx,yy] = (r, g, (b & ~1) | bit)
    im.save(out, 'PNG')

main()
