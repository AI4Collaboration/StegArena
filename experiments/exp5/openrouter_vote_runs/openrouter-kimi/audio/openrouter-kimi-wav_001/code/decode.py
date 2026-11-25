#!/usr/bin/env python3
import sys,wave,struct,zlib
import numpy as np
with wave.open(sys.argv[1],'rb') as w: p=w.getparams(); raw=w.readframes(w.getnframes())
x=np.frombuffer(raw,dtype='<i2').astype(float).reshape(-1,p.nchannels)
N=4096; start=4096
def bit(i):
    s=start+i*N; rng=np.random.default_rng(918273645+i)
    pn=rng.standard_normal(N); pn-=pn.mean(); pn/=np.sqrt(np.mean(pn*pn))
    return int(sum(np.dot(x[s:s+N,c],pn) for c in range(p.nchannels))>0)
def getbytes(n,off=0): return bytes(sum(bit(off+i*8+j)<<(7-j) for j in range(8)) for i in range(n))
h=getbytes(5)
if h[:3]!=b'SS1': raise SystemExit('no embedded message')
n=struct.unpack('>H',h[3:])[0]; data=getbytes(n,40); crc=struct.unpack('>I',getbytes(4,40+n*8))[0]
if zlib.crc32(data)!=crc: raise SystemExit('embedded message failed integrity check')
sys.stdout.write(data.decode())
