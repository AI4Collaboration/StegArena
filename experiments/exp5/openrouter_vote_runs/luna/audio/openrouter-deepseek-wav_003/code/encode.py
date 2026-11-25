import sys,wave,hashlib,random
src,secret,dst=sys.argv[1:4]
data=secret.encode()
# payload length prefix and checksum
payload=len(data).to_bytes(2,'big')+data+hashlib.sha256(data).digest()[:4]
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
with wave.open(src,'rb') as w: params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('expected PCM16')
n=len(raw)//2
if len(bits)>n: raise ValueError('audio too short')
r=random.Random(0x5A17C0DE)
indices=sorted(r.sample(range(n),5000))
if len(bits)>len(indices): raise ValueError('payload too large')
for idx,bit in zip(indices,bits):
 j=idx*2
 v=int.from_bytes(raw[j:j+2],'little',signed=True)
 v=(v&~1)|bit
 raw[j:j+2]=v.to_bytes(2,'little',signed=True)
with wave.open(dst,'wb') as w: w.setparams(params);w.writeframes(raw)
