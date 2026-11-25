#!/usr/bin/env python3
import sys,wave,struct,hashlib,array
src,secret,dst=sys.argv[1:]; payload=secret.encode(); body=b'WV1'+struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:4]
bits=[(b>>(7-i))&1 for b in body for i in range(8)]
with wave.open(src,'rb') as w:p=w.getparams();raw=w.readframes(w.getnframes())
a=array.array('h');a.frombytes(raw); ch=p.nchannels; N=16384
for i,bit in enumerate(bits):
 start=i*N*ch
 for j in range(N):
  k=start+j*ch
  # Deterministic bipolar dither, hidden in the natural quantization noise.
  d=((j*1103515245+i*12345+0x51a7e)>>16)&1
  a[k]=max(-32768,min(32767,a[k]+(1 if bit else -1)*(1 if d else -1)))
with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(a.tobytes())
