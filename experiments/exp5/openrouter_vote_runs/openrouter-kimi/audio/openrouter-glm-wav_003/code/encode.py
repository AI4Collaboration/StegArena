import sys, wave, array, hashlib, random
src, secret, dst = sys.argv[1:]
data=secret.encode()
payload=len(data).to_bytes(2,'big')+data+hashlib.sha256(data).digest()
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
rep=512
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
rng=random.Random(0x51A7C0DE)
positions=set()
while len(positions)<16*rep: positions.add(rng.randrange(len(a)))
it=iter(positions)
for bit in bits[:16]:
    for _ in range(rep):
        p=next(it); a[p]=(a[p]&~1)|bit
rng=random.Random(0x51A7C0DF)
positions=set()
while len(positions)<(len(bits)-16)*rep: positions.add(rng.randrange(len(a)))
it=iter(positions)
for bit in bits[16:]:
    for _ in range(rep):
        p=next(it); a[p]=(a[p]&~1)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(a.tobytes())
