#!/usr/bin/env python3
import sys,wave,array,math,zlib
N=4096
with wave.open(sys.argv[1],'rb') as w:
 ch=w.getnchannels();raw=w.readframes(w.getnframes())
a=array.array('h');a.frombytes(raw)
if sys.byteorder!='little':a.byteswap()
win=[0.5-0.5*math.cos(2*math.pi*i/N) for i in range(N)]
bits=[]
for j in range(38*8):
 start=j*N*ch;base=1250+((j*73+19)%550)
 scores=[]
 for freq in (base,base+10):
  co=[win[i]*math.cos(2*math.pi*freq*i/N) for i in range(N)]
  s=0.0
  for i in range(N):
   v=sum(a[start+i*ch+c] for c in range(ch))
   s+=v*co[i]
  scores.append(s)
 bits.append(int(scores[1]>scores[0]))
p=bytes(sum(bits[i+k]<<(7-k) for k in range(8)) for i in range(0,len(bits),8))
if p[:2]!=b'FQ':raise ValueError('no embedded message')
secret='flag{'+p[2:34].hex()+'}'
if zlib.crc32(secret.encode()).to_bytes(4,'big')!=p[34:38]:raise ValueError('checksum failed')
print(secret,end='')
