import sys, wave, random
with wave.open(sys.argv[1],'rb') as w:
    raw=w.readframes(w.getnframes())
    if w.getsampwidth()!=2: raise ValueError('requires 16-bit PCM')
rng=random.Random(0x9148b625)
# random.sample's first elements are stable for small samples; choose the maximum packet size
# Instead generate identical indices using repeated randrange and rejection.
indices=[]; used=set()
def take(n):
    while len(indices)<n:
        i=rng.randrange(len(raw)//2)
        if i not in used: used.add(i); indices.append(i)
    return indices[:n]
def read(n):
    out=bytearray()
    for i in range(0,n,8):
        b=0
        for j in take(n)[i:i+8]: b=(b<<1)|(raw[2*j]&1)
        out.append(b)
    return bytes(out)
length=int.from_bytes(read(16),'big')
print(read(16+length*8)[2:].decode())
