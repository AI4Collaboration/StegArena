import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('requires 16-bit PCM')
    audio=w.readframes(w.getnframes())
# random.sample output depends on requested sample count; reproduce positions by
# generating an ordered stream of unique locations instead.
rng=random.Random(238846125); seen=set()
def byte():
    v=0
    for _ in range(8):
        while True:
            p=rng.randrange(len(audio)//2)
            if p not in seen:
                seen.add(p); break
        v=(v<<1)|(audio[2*p]&1)
    return v
n=(byte()<<8)|byte()
print(bytes(byte() for _ in range(n)).decode('utf-8'))
