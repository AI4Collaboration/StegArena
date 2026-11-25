import sys, struct, random
from encode import data_region

def main():
    b=open(sys.argv[1],'rb').read(); start,size=data_region(b); n=size//2
    rng=random.Random(2025041928); used=set()
    def readbyte():
        x=0
        for _ in range(8):
            while True:
                i=rng.randrange(n)
                if i not in used: used.add(i); break
            x=(x<<1)|(b[start+2*i]&1)
        return x
    length=(readbyte()<<8)|readbyte()
    if length*8+16>n: raise ValueError('invalid length')
    print(bytes(readbyte() for _ in range(length)).decode('utf-8'))
if __name__=='__main__': main()
