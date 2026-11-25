import sys
from encode import region,groups
b=open(sys.argv[1],'rb').read(); start,n=region(b); gen=groups(n)
def byte():
    v=0
    for _ in range(8):
        bit=0
        for p in next(gen): bit^=b[start+2*p]&1
        v=(v<<1)|bit
    return v
length=(byte()<<8)|byte()
print(bytes(byte() for _ in range(length)).decode())
