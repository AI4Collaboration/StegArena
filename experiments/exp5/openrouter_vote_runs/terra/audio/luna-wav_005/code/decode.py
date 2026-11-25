import sys, random, struct
from encode import data_chunk

def main():
    b=open(sys.argv[1],'rb').read(); start,size=data_chunk(b)
    # sample() depends on total sample count, so generate the full fixed capacity
    # via identical successive draws rather than using an unknown payload length.
    rng=random.Random(0x71834a91c5b2f31d)
    # sample prefix is stable for small samples under Python's pool selection algorithm
    positions=rng.sample(range(size//2),16)
    def val(ps):
        v=0
        for p in ps: v=(v<<1)|(b[start+2*p]&1)
        return v
    n=val(positions)
    if n>65535 or (n+2)*8>size//2: raise ValueError('invalid payload')
    rng=random.Random(0x71834a91c5b2f31d)
    positions=rng.sample(range(size//2),(n+2)*8)
    payload=bytes(val(positions[i:i+8]) for i in range(16,len(positions),8))
    print(payload.decode('utf-8'))
if __name__=='__main__': main()
