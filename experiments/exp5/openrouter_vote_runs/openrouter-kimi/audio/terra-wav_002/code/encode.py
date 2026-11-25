#!/usr/bin/env python3
import sys,wave,struct,zlib,random,array
MAGIC=b'WSP1'; CHIPS=7000
src,secret,dst=sys.argv[1],sys.argv[2].encode(),sys.argv[3]
payload=MAGIC+struct.pack('>H',len(secret))+secret+struct.pack('>I',zlib.crc32(secret)&0xffffffff)
bits=[(v>>(7-j))&1 for v in payload for j in range(8)]
with wave.open(src,'rb') as w: par=w.getparams();raw=w.readframes(w.getnframes())
if par.sampwidth!=2 or par.nchannels!=2: raise ValueError('16-bit stereo WAV required')
a=array.array('h');a.frombytes(raw)
if sys.byteorder!='little':a.byteswap()
for i,b in enumerate(bits):
 r=random.Random(0x51A7E+i);base=i*CHIPS*2
 for j in range(CHIPS):
  c=1 if r.getrandbits(1)==b else -1;k=base+j*2
  if -32768<a[k]<32767:a[k]+=c
  if -32768<a[k+1]<32767:a[k+1]+=c
if sys.byteorder!='little':a.byteswap()
with wave.open(dst,'wb') as w:w.setparams(par);w.writeframes(a.tobytes())
