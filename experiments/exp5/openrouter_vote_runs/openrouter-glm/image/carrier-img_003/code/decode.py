import sys, hashlib
from PIL import Image

def main():
    path = sys.argv[1]
    im = Image.open(path).convert('RGB')
    px = im.load()
    w,h = im.size
    n = w*h
    key = hashlib.sha256(b'steg-key').digest()
    def rand(i):
        d = hashlib.sha256(key + i.to_bytes(4,'big')).digest()
        return int.from_bytes(d,'big') % n
    used = set()
    def getbit(i):
        p = rand(i)
        while p in used:
            p = (p+1)%n
        used.add(p)
        x,y = p%w, p//w
        return px[x,y][0] & 1
    length = 0
    for i in range(32):
        length = (length<<1) | getbit(i)
    data = bytearray()
    for i in range(length):
        b = 0
        for j in range(8):
            b |= getbit(32+i*8+j) << j
        data.append(b)
    print(data.decode('utf-8'))

main()
