import sys, wave, random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('16-bit WAV required')
    frames=w.readframes(w.getnframes())
rng=random.Random(0x5a4312d76b34)
used=set()
def readbyte():
    x=0
    for _ in range(8):
        p=rng.randrange(len(frames)//2)
        while p in used: p=rng.randrange(len(frames)//2)
        used.add(p)
        x=(x<<1)|(frames[2*p]&1)
    return x
length=(readbyte()<<8)|readbyte()
print(bytes(readbyte() for _ in range(length)).decode('utf-8'))
