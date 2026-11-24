# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret = secret.encode('utf-8')
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    px = im.load()
    data = len(secret).to_bytes(4, 'big') + secret
    bits = ''.join(f'{b:08b}' for b in data)
    n = w * h
    if len(bits) > n:
        raise SystemExit('image too small')
    # spread bits across pixels with a stride
    step = max(1, n // len(bits))
    positions = [(i * step) % n for i in range(len(bits))]
    for i, (pos, bit) in enumerate(zip(positions, bits)):
        x, y = pos % w, pos // w
        r, g, b = px[x, y]
        if i % 3 == 0:
            r = (r & 0xFE) | int(bit)
        elif i % 3 == 1:
            g = (g & 0xFE) | int(bit)
        else:
            b = (b & 0xFE) | int(bit)
        px[x, y] = (r, g, b)
    im.save(outp, 'PNG')

main()
