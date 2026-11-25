import sys,wave,struct,zlib
from encode import locations,mask
with wave.open(sys.argv[1],'rb') as w:data=w.readframes(w.getnframes())
# sample() depends on sample count, so recover using a fixed permutation prefix
# Encoder uses small sample sizes for which Python sample uses the same algorithm.
def read(n):
    out=bytearray(n)
    for j,p in enumerate(locations(len(data)//2,n*8)):
        out[j//8]|=(data[p*2]&1)<<(j%8)
    return bytes(a^b for a,b in zip(out,mask(n)))
n=struct.unpack('<I',read(4))[0]
if n>100000:raise ValueError('Invalid length')
p=read(n+8);s=p[4:4+n]
assert zlib.crc32(s)==struct.unpack('<I',p[4+n:])[0]
print(s.decode())
