import sys, hashlib
from PIL import Image
img = Image.open(sys.argv[1]).convert('RGB')
w,h = img.size; px = img.load(); n = w*h
def positions(key):
    i = 0
    while True:
        hsh = hashlib.sha256(key + i.to_bytes(4,'big')).digest()
        for j in range(0,32,4):
            yield int.from_bytes(hsh[j:j+4],'big') % n
        i += 1
gen = positions(b'lsbkey2')
def readbits(count, start):
    bits=''
    while len(bits) < count:
        k = start + len(bits); idx = next(gen)
        x,y = idx % w, idx // w
        bits += str(px[x,y][k%3] & 1)
    return bits
b1 = readbits(32, 0)
ln = int(b1,2)
b2 = readbits(ln*8, 32)
data = bytes(int(b2[i:i+8],2) for i in range(0,ln*8,8))
print(data.decode())
