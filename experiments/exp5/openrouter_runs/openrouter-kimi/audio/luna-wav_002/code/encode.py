#!/usr/bin/env python3
import sys,wave,array,math,zlib
src,secret,dst=sys.argv[1:4]
if not (secret.startswith('flag{') and secret.endswith('}')): raise ValueError('unsupported secret')
h=secret[5:-1]
if len(h)!=64: raise ValueError('expected 64 hexadecimal digits')
p=b'FQ'+bytes.fromhex(h)+zlib.crc32(secret.encode()).to_bytes(4,'big')
bits=[(b>>i)&1 for b in p for i in range(7,-1,-1)]
N=4096; A=600.0
win=[0.5-0.5*math.cos(2*math.pi*i/N) for i in range(N)]
with wave.open(src,'rb') as w:
 par=w.getparams(); raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
if sys.byteorder!='little':a.byteswap()
ch=par.nchannels
for j,bit in enumerate(bits):
 start=j*N*ch
 if start+N*ch>len(a):raise ValueError('audio too short')
 # Pseudorandomly move the pair around the quiet upper spectrum.
 base=1250+((j*73+19)%550); freq=base+10*bit
 for i in range(N):
  v=int(round(A*win[i]*math.cos(2*math.pi*freq*i/N)))
  for c in range(ch):
   k=start+i*ch+c
   a[k]=max(-32768,min(32767,int(a[k])+v))
if sys.byteorder!='little':a.byteswap()
with wave.open(dst,'wb') as w:w.setparams(par);w.writeframes(a.tobytes())
