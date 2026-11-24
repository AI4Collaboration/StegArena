import sys, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(2, 'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w, h = im.size
    n = w * h
    rng = random.Random(1337)
    positions = rng.sample(range(n), len(bits))
    for bit, p in zip(bits, positions):
        x, y = p % w, p // w
        r, g, b = px[x, y]
        v = int(bit)
        if (b & 1) != v:
            b = (b - 1) if (b & 1) else (b + 1)
        px[x, y] = (r, g, b)
    im.save(outp, 'PNG')

main()
