import sys,wave,random,hashlib,struct,os
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
import array
samples=array.array('h',data)
for i in range(len(samples)): samples[i]=samples[i]//2
data=bytearray(samples.tobytes())
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
mask=hashlib.shake_256(b'audio-dither-v1').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,mask))
r=random.Random(9372065281)
positions=r.sample(range(len(data)//2),8192)
if len(payload)*8>len(positions): raise ValueError('too long')
for k in range(len(payload)*8):
    p=2*positions[k]; data[p]=(data[p]&254)|((payload[k//8]>>(k%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
