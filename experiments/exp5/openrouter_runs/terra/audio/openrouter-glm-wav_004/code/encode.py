import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
payload = secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('requires 16-bit PCM')
packet=struct.pack('>H',len(payload))+payload
bits=[(b>>i)&1 for b in packet for i in range(7,-1,-1)]
rng=random.Random(0x9148b625)
for index,bit in zip(rng.sample(range(len(raw)//2),len(bits)),bits):
    p=index*2; raw[p]=(raw[p]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(raw)
