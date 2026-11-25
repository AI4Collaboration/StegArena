import sys
from encode import data_chunk, positions
b=open(sys.argv[1],'rb').read(); start,n=data_chunk(b); slots=positions(n)
def getbyte(i):
    x=0
    for j in range(8): x=(x<<1)|(b[start+2*slots[i*8+j]]&1)
    return x
length=(getbyte(0)<<8)|getbyte(1)
if length>254: raise ValueError('Invalid payload')
print(bytes(getbyte(i+2) for i in range(length)).decode('utf-8'))
