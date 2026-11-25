import sys, struct
from encode import data_range,positions,stream
b=open(sys.argv[1],'rb').read(); start,n=data_range(b); pos=positions(n//2)
def take():
    v=0
    for _ in range(8): v=(v<<1)|(b[start+2*next(pos)]&1)
    return v
first=bytes([take(),take()]); key=stream(2); length=struct.unpack('>H',bytes(x^y for x,y in zip(first,key)))[0]
assert (length+2)*8<=n//2
payload=first+bytes(take() for _ in range(length)); s=bytes(x^y for x,y in zip(payload,stream(len(payload))))[2:]
print(s.decode())
