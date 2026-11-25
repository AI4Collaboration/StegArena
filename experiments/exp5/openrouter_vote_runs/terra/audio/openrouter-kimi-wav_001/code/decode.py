import sys
from encode import data_info,indices
b,start,count=data_info(sys.argv[1])
ix=indices(count)
def getbyte(n):
    x=0
    for idx in ix[n*8:n*8+8]: x=(x<<1)|(b[start+idx*2]&1)
    return x
length=(getbyte(0)<<8)|getbyte(1)
if length>1022: raise ValueError('invalid payload')
print(bytes(getbyte(i+2) for i in range(length)).decode())
