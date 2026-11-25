#!/usr/bin/env python3
import sys,wave,struct,hashlib,array
with wave.open(sys.argv[1],'rb') as w:ch=w.getnchannels();raw=w.readframes(w.getnframes())
a=array.array('h');a.frombytes(raw);N=16384; vals=[]
for i in range(min(720,len(a)//(N*ch))):
 s=0;start=i*N*ch
 for j in range(N):
  d=((j*1103515245+i*12345+0x51a7e)>>16)&1
  s+=a[start+j*ch]*(1 if d else -1)
 vals.append(s)
def tb(n):
 bits=[int(v>=0) for v in vals[:n]]
 return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,n,8))
h=tb(40)
if h[:3]!=b'WV1':raise ValueError('no message')
n=struct.unpack('>H',h[3:])[0];body=tb((5+n+4)*8);payload=body[5:-4]
if hashlib.sha256(payload).digest()[:4]!=body[-4:]:raise ValueError('checksum mismatch')
sys.stdout.write(payload.decode())
