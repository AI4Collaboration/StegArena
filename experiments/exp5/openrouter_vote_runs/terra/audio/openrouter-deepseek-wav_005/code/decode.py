import sys,random
from encode import data_range

def main():
    b=open(sys.argv[1],'rb').read(); start,n=data_range(b)
    rng=random.Random(803419672773517); used=set()
    def getbyte():
        x=0
        for _ in range(8):
            pos=rng.randrange(n//2)
            while pos in used: pos=rng.randrange(n//2)
            used.add(pos); x=(x<<1)|(b[start+2*pos]&1)
        return x
    length=int.from_bytes(bytes(getbyte() for _ in range(4)),'big')
    if length>n//16-4: raise ValueError('invalid length')
    print(bytes(getbyte() for _ in range(length)).decode('utf-8'))
if __name__=='__main__': main()
