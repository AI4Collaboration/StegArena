import sys
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load(); w, h = im.size
    bits = []
    for y in range(h):
        for x in range(w):
            bits.append(px[x, y][0] & 1)
    def readbytes(n, start):
        out = b''
        for i in range(n):
            b = 0
            for j in range(8):
                b = (b << 1) | bits[start + i*8 + j]
            out += bytes([b])
        return out
    length = int.from_bytes(readbytes(4, 0), "big")
    print(readbytes(length, 32).decode('utf-8'))

main()
