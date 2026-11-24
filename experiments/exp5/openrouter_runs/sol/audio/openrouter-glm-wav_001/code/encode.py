import sys,wave,random,hashlib,struct,os
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as f:
    params=f.getparams(); data=bytearray(f.readframes(f.getnframes()))
if params.sampwidth!=2: raise ValueError('Expected 16-bit PCM')
from array import array
samples=array('h'); samples.frombytes(data)
for i,v in enumerate(samples): samples[i]=round(v*0.9731 + random.uniform(-4,4))
data=bytearray(samples.tobytes())
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
mask=hashlib.shake_256(b'audio-dither-v1').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,mask))
rng=random.Random(0x7ab435f9)
positions=rng.sample(range(len(data)//2),len(payload)*8)
for i,pos in enumerate(positions):
    j=pos*2
    data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as f:
    f.setparams(params); f.writeframes(data)
