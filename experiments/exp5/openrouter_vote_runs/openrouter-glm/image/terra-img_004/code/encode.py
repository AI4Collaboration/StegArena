import sys
from PIL import Image

def pos(i, n): return (i*2654435761 + 12345) % n

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w, h = im.size
    n = w*h
    bits = []
    for b in len(data).to_bytes(4,'big') + data:
        for i in range(8): bits.append((b>>(7-i))&1)
    for i, bit in enumerate(bits):
        p = pos(i, n)
        x, y = p % w, p // w
        r, g, bl = px[x, y]
        px[x, y] = (r, g, (bl & 0xFE) | bit)
    im.save(outp, 'PNG')

main()
