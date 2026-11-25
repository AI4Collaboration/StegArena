#!/usr/bin/env python3
import sys,wave,struct,zlib
import numpy as np
if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
src,secret,dst=sys.argv[1:]
data=secret.encode(); packet=b'SS1'+struct.pack('>H',len(data))+data+struct.pack('>I',zlib.crc32(data))
bits=np.unpackbits(np.frombuffer(packet,dtype=np.uint8))
with wave.open(src,'rb') as w: p=w.getparams(); raw=w.readframes(w.getnframes())
if p.sampwidth!=2: raise ValueError('16-bit PCM required')
x=np.frombuffer(raw,dtype='<i2').astype(np.float64).reshape(-1,p.nchannels)
N=4096; start=4096
for i,b in enumerate(bits):
    s=start+i*N
    if s+N>len(x): raise ValueError('audio too short')
    rng=np.random.default_rng(918273645+i)
    pn=rng.standard_normal(N); pn-=pn.mean(); pn/=np.sqrt(np.mean(pn*pn))
    for c in range(p.nchannels):
        rms=np.sqrt(np.mean(x[s:s+N,c]**2))
        amp=max(1.0,min(1000.0,rms*0.2))
        x[s:s+N,c]+=amp*pn*(1 if b else -1)
x=np.clip(np.rint(x),-32768,32767).astype('<i2')
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(x.tobytes())
