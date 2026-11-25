import sys, struct
from encode import data_chunk, positions

def main():
    b=open(sys.argv[1],'rb').read(); start,n=data_chunk(b)
    # Reinitialize the PRNG so the prefix is identical to the encoder's sequence.
    # random.sample's output prefix can depend on the requested sample size,
    # so use the fixed full-length sequence instead.
    import random
    r=random.Random(7213490821)
    # Indices are generated using rejection sampling below.
    used=set()
    def read_byte():
        v=0
        for _ in range(8):
            idx=r.randrange(n//2)
            while idx in used: idx=r.randrange(n//2)
            used.add(idx)
            v=(v<<1)|(b[start+2*idx]&1)
        return v
    length=(read_byte()<<8)|read_byte()
    if length>65535 or (length+2)*8>n//2: raise ValueError('invalid length')
    print(bytes(read_byte() for _ in range(length)).decode('utf-8'))
if __name__=='__main__': main()
