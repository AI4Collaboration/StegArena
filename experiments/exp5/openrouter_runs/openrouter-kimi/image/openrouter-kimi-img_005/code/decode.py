#!/usr/bin/env python3
import sys, hashlib, struct, zlib, random
from PIL import Image

def stream(key,n):
    out=b''; i=0
    while len(out)<n:
        out+=hashlib.sha256(key+struct.pack('>I',i)).digest(); i+=1
    return out[:n]
im=Image.open(sys.argv[1]).convert('RGB')
flat=[v for p in im.getdata() for v in p]
key=b'quiet-dunes-v1'
rng=random.Random(int.from_bytes(hashlib.sha256(key).digest()[:8],'big'))
# Length is fixed by the two-byte header; first recover it.
pos=rng.sample(range(len(flat)),3*(2+255+4)*8)
def getbits(count):
    vals=[]
    for i in range(count):
        votes=[(flat[pos[3*i+j]]>>1)&1 for j in range(3)]
        vals.append(1 if sum(votes)>=2 else 0)
    return vals
bits=getbits(16)
length=struct.unpack('>H',bytes(a^b for a,b in zip(bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,16,8)),stream(key,2))))[0]
bits=getbits((length+6)*8)
data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
data=bytes(a^b for a,b in zip(data,stream(key,len(data))))
secret=data[2:-4]
assert struct.unpack('>H',data[:2])[0]==len(secret)
assert zlib.crc32(secret)==struct.unpack('>I',data[-4:])[0]
sys.stdout.write(secret.decode())
