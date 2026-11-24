#!/usr/bin/env python3
import sys,wave,array,random,zlib
BLOCK=16384
TAPS=((0,1,2,3),(0,-1,2,-3),(0,1,-2,-3),(0,-1,-2,3))
def main():
 with wave.open(sys.argv[1],'rb') as w:
  assert w.getsampwidth()==2 and w.getnchannels()==2
  a=array.array('h');a.frombytes(w.readframes(w.getnframes()))
 rng=random.Random(0x51A7E);vals=[]
 for k in range(608):
  base=k*BLOCK*2;score=0
  for i in range(0,BLOCK*2,16):
   p=1 if rng.getrandbits(1) else -1
   for tap in TAPS:
    for off,mul in zip(tap,(1,-1)):
     j=base+i+off*2;score+=p*mul*a[j]
  vals.append(score>0)
 data=bytes(sum(vals[k+j]<<j for j in range(8)) for k in range(0,len(vals)-7,8))
 n=int.from_bytes(data[:2],'little');secret=data[2:2+n];crc=int.from_bytes(data[2+n:6+n],'little')
 if crc!=zlib.crc32(secret):raise SystemExit('decode failed: CRC mismatch')
 sys.stdout.write(secret.decode())
if __name__=='__main__':main()
