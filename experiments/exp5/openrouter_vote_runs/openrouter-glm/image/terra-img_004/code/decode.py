import sys
from PIL import Image

def pos(i, n): return (i*2654435761 + 12345) % n

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load()
    w, h = im.size
    n = w*h
    def read(count):
        bits = []
        for i in range(count):
            p = pos(i, n)
            bits.append(px[p % w, p // w][2] & 1)
        return bits
    length = 0
    for b in read(32): length = (length<<1)|b
    out = bytearray()
    bits = read(32 + 8*length)[32:]
    for i in range(0, len(bits), 8):
        v = 0
        for b in bits[i:i+8]: v = (v<<1)|b
        out.append(v)
    print(out.decode('utf-8'))

main()
