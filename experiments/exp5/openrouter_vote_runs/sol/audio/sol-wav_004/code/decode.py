import sys,wave,struct
from encode import positions,mask
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
n=len(data)//2

def extract(size):
    ps=positions(n,size*8)
    raw=bytes(sum((data[2*ps[j*8+i]]&1)<<i for i in range(8)) for j in range(size))
    return bytes(a^b for a,b in zip(raw,mask(size)))
length=struct.unpack('>I',extract(4))[0]
if length>65536: raise ValueError('Invalid message length')
print(extract(length+4)[4:].decode())
