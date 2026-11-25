import sys,struct,random
from encode import data_chunk
b=open(sys.argv[1],'rb').read(); start,n=data_chunk(b)
r=random.Random(451731)
def readbyte():
    x=0
    for _ in range(8): x=(x<<1)|(b[start+2*r.randrange(n//2)]&1)
    return x
length=(readbyte()<<8)|readbyte()
print(bytes(readbyte() for _ in range(length)).decode())
