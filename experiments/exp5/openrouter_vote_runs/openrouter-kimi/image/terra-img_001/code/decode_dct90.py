import sys,struct,zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from encode import read_png,coef,positions
w,h,p=read_png(sys.argv[1]); pos=positions(w,h); offset=0
def getbit(k):
    votes=[]
    for rep in range(5):
        bx,by=pos[k*5+rep]; b=[[float(p[((by*8+y)*w+bx*8+x)*3+2]) for x in range(8)] for y in range(8)]
        votes.append(coef(b,3,4)>coef(b,4,3))
    return sum(votes)>=3
def take(n):
 global offset
 out=bytes(sum(getbit(offset+k*8+j)<<(7-j) for j in range(8)) for k in range(n)); offset+=n*8; return out
assert take(4)==b'DCT2'; n=struct.unpack('>I',take(4))[0]; payload=take(n); crc=struct.unpack('>I',take(4))[0]
print(zlib.decompress(payload).decode())
