import sys, wave, random
with wave.open(sys.argv[1],'rb') as f:
    if f.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    frames=f.readframes(f.getnframes())
rng=random.Random(92711804)
seen=set()
def readbyte():
    value=0
    for _ in range(8):
        while True:
            idx=rng.randrange(len(frames)//2)
            if idx not in seen:
                seen.add(idx); break
        value=(value<<1)|(frames[idx*2]&1)
    return value
length=(readbyte()<<8)|readbyte()
print(bytes(readbyte() for _ in range(length)).decode('utf-8'))
