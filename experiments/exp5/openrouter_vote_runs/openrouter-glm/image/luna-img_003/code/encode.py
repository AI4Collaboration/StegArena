import sys, random
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    im = Image.open(inp).convert('RGB')
    w,h = im.size
    px = im.load()
    n = w*h*3
    if len(bits) > n//100:
        raise SystemExit('too large')
    rng = random.Random(1337421199)
    positions = rng.sample(range(n), len(bits))
    for pos, bit in zip(positions, bits):
        p = pos//3
        c = pos%3
        x, y = p % w, p // w
        r,g,b = px[x,y]
        v = [r,g,b]
        v[c] = (v[c] & 0xFE) | int(bit)
        px[x,y] = (v[0],v[1],v[2])
    im.save(out, 'PNG')

main()
