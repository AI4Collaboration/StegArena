#!/usr/bin/env python3
import sys,wave,array,random,zlib
BLOCK=16384
AMP=12
TAPS=((0,1,2,3),(0,-1,2,-3),(0,1,-2,-3),(0,-1,-2,3))
def main():
 src,secret,dst=sys.argv[1],sys.argv[2].encode(),sys.argv[3]
 payload=len(secret).to_bytes(2,'little')+secret+zlib.crc32(secret).to_bytes(4,'little')
 bits=[(b>>j)&1 for b in payload for j in range(8)]
 with wave.open(src,'rb') as w:params=w.getparams();raw=w.readframes(w.getnframes())
 assert params.sampwidth==2 and params.nchannels==2
 a=array.array('h');a.frombytes(raw);assert len(bits)*BLOCK*2<=len(a)
 rng=random.Random(0x51A7E)
 for k,bit in enumerate(bits):
  base=k*BLOCK*2
  for i in range(0,BLOCK*2,16):
   p=1 if rng.getrandbits(1) else -1
   if not bit:p=-p
   for tap in TAPS:
    for off,mul in zip(tap,(1,-1)):
     j=base+i+off*2
     a[j]=max(-32768,min(32767,a[j]+p*mul*AMP))
 with wave.open(dst,'wb') as w:w.setparams(params);w.writeframes(a.tobytes())
if __name__=='__main__':main()
