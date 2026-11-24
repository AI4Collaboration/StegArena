#!/usr/bin/env python3
import sys,wave,array,random,hashlib
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
if sys.byteorder!='little': a.byteswap()
r=random.Random(0x5EED1234); first=r.sample(range(len(a)),16)
r=random.Random(0x5EED1234)
# Length is encrypted, so extract a fixed maximum-sized header/payload region.
pos=r.sample(range(len(a)),16+8*1024)
def getbits(ps): return bytes(sum((a[p]&1)<<(7-i) for i,p in enumerate(ps[j:j+8])) for j in range(0,len(ps),8))
key=b'audio-message-v1'
stream=b''.join(hashlib.sha256(key+i.to_bytes(4,'big')).digest() for i in range(33))
dec=bytes(x^y for x,y in zip(getbits(pos),stream))
n=int.from_bytes(dec[:2],'big')
if n>1024: raise ValueError('invalid message')
sys.stdout.write(dec[2:2+n].decode('utf-8'))
