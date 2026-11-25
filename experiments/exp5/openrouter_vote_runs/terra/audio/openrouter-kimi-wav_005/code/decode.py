import sys,random,struct,zlib
from encode import data_range
b=open(sys.argv[1],'rb').read(); start,size=data_range(b); rng=random.Random(0x472514ad927); used=set()
def read(n):
    out=bytearray()
    for _ in range(n):
        x=0
        for _ in range(8):
            idx=rng.randrange(size//2)
            while idx in used: idx=rng.randrange(size//2)
            used.add(idx); x=(x<<1)|(b[start+idx*2]&1)
        out.append(x)
    return bytes(out)
mode=read(1)[0]; length=struct.unpack('>H',read(2))[0]; msg=read(length); crc=struct.unpack('>I',read(4))[0]
if zlib.crc32(msg)!=crc: raise ValueError('invalid checksum')
print('flag{'+msg.hex()+'}' if mode==1 else msg.decode())
