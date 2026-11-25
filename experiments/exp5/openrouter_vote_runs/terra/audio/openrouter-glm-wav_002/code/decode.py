import sys,struct
from encode import data_bounds,positions
b=open(sys.argv[1],'rb').read(); start,n=data_bounds(b)
def get(count):
    out=bytearray((count+7)//8)
    for k,pos in enumerate(positions(n,count)):
        out[k//8]|=(b[start+2*pos]&1)<<(7-k%8)
    return bytes(out)
length=struct.unpack('>H',get(16))[0]
print(get((length+2)*8)[2:].decode('utf-8'))
