import sys, wave, random, struct

def main():
    with wave.open(sys.argv[1],'rb') as w:
        if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
        samples=w.readframes(w.getnframes())
    count=len(samples)//2
    # Random.sample produces the same prefix for a given population and seed
    # when the sample sizes are both in its pool-sampling regime. Instead,
    # generate positions with repeated randrange, as done by the encoder.
    rng=random.Random(0x9ac71b3d02ef)
    # Header positions are recovered via a full-length sample only if length is known;
    # use rejection sampling to allow streaming instead.
    seen=set()
    def get(n):
        out=bytearray()
        for _ in range(n):
            b=0
            for _ in range(8):
                p=rng.randrange(count)
                while p in seen: p=rng.randrange(count)
                seen.add(p); b=(b<<1)|(samples[p*2]&1)
            out.append(b)
        return bytes(out)
    length=struct.unpack('>H',get(2))[0]
    print(get(length).decode('utf-8'))
if __name__=='__main__': main()
