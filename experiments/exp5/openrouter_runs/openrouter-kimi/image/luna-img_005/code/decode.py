import sys,struct,zlib,hashlib
sys.path.insert(0,'/workspace/code')
from encode import read_png
w,h,rows=read_png(sys.argv[1]); n=w*h
seed=int.from_bytes(hashlib.sha256(b'dune-stego-v1').digest()[:8],'big'); used=set()
def bit(i):
    x=(i*2654435761+seed)%n
    while x in used: x=(x+1)%n
    used.add(x); return (rows[x//w][(x%w)*3+2]>>3)&1
length=int(''.join(str(bit(i)) for i in range(32)),2)
if length>10000: raise ValueError('invalid payload')
bits=[bit(i) for i in range(32,32+length*8)]
data=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
print(data.decode())
