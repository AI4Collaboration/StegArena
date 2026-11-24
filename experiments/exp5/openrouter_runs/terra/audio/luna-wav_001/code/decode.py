import sys, struct, random
from encode import data_region

def main():
    buf=open(sys.argv[1],'rb').read(); start,n=data_region(buf)
    rng=random.Random(8459217)
    positions=[]; used=set()
    def extend(count):
        while len(positions)<count:
            pos=rng.randrange(n//2)
            if pos not in used: positions.append(pos); used.add(pos)
    extend(16)
    def read(ps):
        out=bytearray()
        for j in range(0,len(ps),8):
            x=0
            for p in ps[j:j+8]: x=(x<<1)|(buf[start+2*p]&1)
            out.append(x)
        return bytes(out)
    size=struct.unpack('>H',read(positions))[0]
    extend((size+2)*8)
    print(read(positions)[2:].decode('utf-8'))
if __name__=='__main__': main()
