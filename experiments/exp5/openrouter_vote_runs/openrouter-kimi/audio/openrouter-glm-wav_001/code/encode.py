#!/usr/bin/env python3
import sys, wave, array, random
if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
src, secret, dst=sys.argv[1:]
data=secret.encode(); payload=b'STG1'+len(data).to_bytes(2,'big')+data
bits=[(v>>(7-j))&1 for v in payload for j in range(8)]
with wave.open(src,'rb') as w:
    p=w.getparams(); raw=w.readframes(w.getnframes())
if p.sampwidth!=2: raise ValueError('16-bit PCM required')
a=array.array('h'); a.frombytes(raw)
if sys.byteorder!='little': a.byteswap()
chip=8192; rng=random.Random(0x51A7C0DE)
for i,b in enumerate(bits):
    for j in range(chip):
        pn=1 if rng.getrandbits(1) else -1
        if not b: pn=-pn
        k=(i*chip+j)*p.nchannels
        for c in range(p.nchannels):
            v=a[k+c]+pn
            a[k+c]=max(-32768,min(32767,v))
with wave.open(dst,'wb') as w:
    w.setparams(p)
    if sys.byteorder!='little': a.byteswap()
    w.writeframes(a.tobytes())
