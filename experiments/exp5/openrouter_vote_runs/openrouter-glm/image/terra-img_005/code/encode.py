import sys
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    bits = list(len(data).to_bytes(4, "big")) + list(data)
    bitstream = ''.join(f'{b:08b}' for b in bits)
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w, h = im.size
    idx = 0
    for y in range(h):
        for x in range(w):
            if idx >= len(bitstream): break
            r, g, b = px[x, y]
            bit = int(bitstream[idx])
            r = (r & 0xFE) | bit
            px[x, y] = (r, g, b)
            idx += 1
        if idx >= len(bitstream): break
    im.save(outp, 'PNG')

main()
