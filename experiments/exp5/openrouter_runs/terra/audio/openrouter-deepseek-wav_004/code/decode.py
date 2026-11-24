import sys,struct,random
from encode import data_region

def main():
    b=open(sys.argv[1],'rb').read(); start,n=data_region(b)
    # Sample sequentially with the same generator as random.sample: its result
    # has prefix consistency when the population is sufficiently large.
    rng=random.Random(0x6f13d5a80419bc27)
    seen=set()
    def getbit():
        p=rng.randrange(n//2)
        while p in seen: p=rng.randrange(n//2)
        seen.add(p); return b[start+2*p]&1
    def getbyte():
        v=0
        for _ in range(8): v=(v<<1)|getbit()
        return v
    length=int.from_bytes(bytes(getbyte() for _ in range(4)),'big')
    if length>100000: raise ValueError('invalid length')
    print(bytes(getbyte() for _ in range(length)).decode('utf-8'))
if __name__=='__main__': main()
