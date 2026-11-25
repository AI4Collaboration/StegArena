import sys
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    img = Image.open(inp).convert('RGB').resize((400, 225), Image.LANCZOS)
    px = img.load()
    w, h = img.size
    data = secret.encode('utf-8')
    bits = []
    for b in data:
        for i in range(8):
            bits.append((b >> (7 - i)) & 1)
    n = len(bits)
    total = w * h
    step = total // n
    for k, bit in enumerate(bits):
        idx = k * step
        x, y = idx % w, idx // w
        r, g, b = px[x, y]
        px[x, y] = ((r & ~1) | bit, g, b)
    img.save(out, 'PNG', optimize=True)

main()
