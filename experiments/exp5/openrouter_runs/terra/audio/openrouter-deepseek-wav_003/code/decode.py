import sys
from encode import data_chunk, mask, positions

def main():
    buf=open(sys.argv[1],'rb').read(); start,n=data_chunk(buf)
    # Recreate the PRNG sequence incrementally; sample() prefixes vary with k,
    # so encoder uses a fixed-size random permutation alternative below.
    import random
    rng=random.Random(0x764189fadbc35222); used=set()
    def read_byte():
        x=0
        for _ in range(8):
            while True:
                pos=rng.randrange(n//2)
                if pos not in used: used.add(pos); break
            x=(x<<1)|(buf[start+2*pos]&1)
        return x
    prefix=bytes(read_byte() for _ in range(2)); length=int.from_bytes(bytes(a^b for a,b in zip(prefix,mask(2))),'big')
    raw=prefix+bytes(read_byte() for _ in range(length))
    secret=bytes(a^b for a,b in zip(raw,mask(len(raw))))[2:]
    print(secret.decode('utf-8'))
if __name__=='__main__': main()
