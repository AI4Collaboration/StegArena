import sys,wave,struct,zlib
from encode import locations
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
loc=locations(len(data)//2)
def extract(count):
    result=bytearray(count)
    for i in range(count*8): result[i//8]|=(data[2*loc[i]]&1)<<(7-i%8)
    return bytes(result)
n=struct.unpack('>H',extract(2))[0]
assert n<=1018
payload=extract(n+6); raw=payload[2:2+n]
assert zlib.crc32(raw)==struct.unpack('>I',payload[2+n:])[0]
print(raw.decode())
