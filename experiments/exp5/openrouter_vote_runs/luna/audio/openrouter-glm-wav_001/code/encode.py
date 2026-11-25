import sys,wave,random
from pathlib import Path
p,secret,out=sys.argv[1:]
raw=bytearray(Path(p).read_bytes())
# PCM wav: samples start at 44 for supplied canonical WAV
with wave.open(p,'rb') as w:
    n=w.getnframes()*w.getnchannels(); width=w.getsampwidth(); params=w.getparams()
if width != 2: raise ValueError('expected 16-bit PCM')
# Keep WAV header/chunks unchanged. Pick quiet samples uniformly distributed throughout the recording.
start=44
samples=[int.from_bytes(raw[start+2*i:start+2*i+2], 'little', signed=True) for i in range(n)]
payload=secret.encode()
bits=[(b>>j)&1 for b in payload for j in range(8)]
# Deterministic pseudorandom order, restricted to low-amplitude samples.
candidates=[i for i,x in enumerate(samples) if abs(x)<1800]
r=random.Random(638102)
r.shuffle(candidates)
if len(candidates)<len(bits): raise ValueError('insufficient capacity')
for i,bit in zip(candidates,bits):
    x=samples[i]
    if (x & 1)!=bit:
        samples[i]=x+1 if x<32767 else x-1
for i,x in zip(candidates,bits):
    raw[start+2*i:start+2*i+2]=int(x).to_bytes(2,'little',signed=True)
Path(out).write_bytes(raw)
