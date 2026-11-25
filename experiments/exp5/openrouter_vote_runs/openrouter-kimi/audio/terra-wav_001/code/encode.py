import sys, wave, array, random
src, secret, dst = sys.argv[1:4]
data = b'WV01' + len(secret.encode()).to_bytes(2,'little') + secret.encode()
bits = [(b >> i) & 1 for b in data for i in range(7,-1,-1)]
N = 10000
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=w.readframes(w.getnframes())
assert params.sampwidth==2 and len(bits)*N <= params.nframes
samples=array.array('h'); samples.frombytes(raw)
if sys.byteorder!='little': samples.byteswap()
rng=random.Random(0x51A7C0DE)
for k,bit in enumerate(bits):
    off=k*N*2
    for j in range(N):
        p=1 if rng.getrandbits(1) else -1
        if not bit: p=-p
        for c in range(2):
            i=off+2*j+c
            v=samples[i]+256*p
            samples[i]=max(-32768,min(32767,v))
if sys.byteorder!='little': samples.byteswap()
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(samples.tobytes())
