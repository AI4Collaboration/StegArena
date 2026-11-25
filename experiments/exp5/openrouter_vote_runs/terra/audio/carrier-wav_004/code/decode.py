import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
    params=w.getparams(); frames=w.readframes(w.getnframes())
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
# random.sample's prefix varies with sample size; reproduce generator by sampling fixed size
rng=random.Random(0x583da8d4ec19019a)
# encoder and decoder use sequential unique choices
seen=set()
def bit():
    while True:
        p=rng.randrange(len(frames)//2)
        if p not in seen:
            seen.add(p); return frames[2*p]&1
def read(n):
    out=bytearray()
    for _ in range(n):
        v=0
        for _ in range(8): v=(v<<1)|bit()
        out.append(v)
    return bytes(out)
n=struct.unpack('>H',read(2))[0]
print(read(n).decode('utf-8'))
