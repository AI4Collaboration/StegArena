#!/usr/bin/env python3
import sys, wave, array, random, hashlib
inp, secret, out = sys.argv[1:4]
data=secret.encode('utf-8')
if len(data)>65535: raise ValueError('secret too long')
plain=len(data).to_bytes(2,'big')+data
key=b'audio-message-v1'
stream=b''.join(hashlib.sha256(key+i.to_bytes(4,'big')).digest() for i in range((len(plain)+31)//32))
payload=bytes(x^y for x,y in zip(plain,stream))
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
with wave.open(inp,'rb') as w: params=w.getparams(); raw=w.readframes(w.getnframes())
if params.sampwidth!=2: raise ValueError('16-bit PCM required')
a=array.array('h'); a.frombytes(raw)
if sys.byteorder!='little': a.byteswap()
r=random.Random(0x5EED1234)
pos=r.sample(range(len(a)),len(bits))
for p,b in zip(pos,bits): a[p]=(a[p]&~1)|b
if sys.byteorder!='little': a.byteswap()
with wave.open(out,'wb') as w: w.setparams(params); w.writeframes(a.tobytes())
