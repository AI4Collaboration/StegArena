import sys,wave,array,random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    raw=w.readframes(w.getnframes())
samples=array.array('h'); samples.frombytes(raw)
if sys.byteorder!='little': samples.byteswap()
# Random.sample's prefix depends on sample size, so reproduce selection from a fixed sequence.
rng=random.Random(87123451657)
# Obtain length using the first 16 picks of the same random generator.
used=set()
def bit():
    while True:
        i=rng.randrange(len(samples))
        if i not in used:
            used.add(i); return samples[i]&1
def byte():
    v=0
    for _ in range(8): v=(v<<1)|bit()
    return v
length=(byte()<<8)|byte()
print(bytes(byte() for _ in range(length)).decode('utf-8'))
