import sys,wave,random,hashlib
p=sys.argv[1]
with wave.open(p,'rb') as w:
    params=w.getparams(); b=w.readframes(params.nframes)
seed=b'audio-cover-v1'
r=random.Random(int.from_bytes(hashlib.sha256(seed).digest(),'big'))
indices=r.sample(range(len(b)//2),560)
out=bytearray(70)
for j,idx in enumerate(indices):
    out[j//8]|=(b[idx*2]&1)<<(7-j%8)
print(out.decode())
