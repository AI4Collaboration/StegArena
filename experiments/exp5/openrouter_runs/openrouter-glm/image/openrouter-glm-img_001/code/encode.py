import sys, random
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    n = len(data)
    header = n.to_bytes(4, 'big')
    payload = header + data
    bits = ''.join(f'{b:08b}' for b in payload)
    img = Image.open(inp).convert('RGB')
    px = img.load()
    w, h = img.size
    total = w * h
    if len(bits) > total:
        raise SystemExit('image too small')
    rng = random.Random(20240607)
    positions = rng.sample(range(total), len(bits))
    for i, ch in enumerate(bits):
        p = positions[i]
        y, x = divmod(p, w)
        r, g, b = px[x, y]
        v = int(ch)
        # embed in green channel LSB
        g = (g & 0xFE) | v
        px[x, y] = (r, g, b)
    img.save(out, 'PNG')

main()
