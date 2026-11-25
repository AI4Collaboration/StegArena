import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
data=secret.encode('utf-8')
if len(data)>65535: raise ValueError('secret too long')
payload=struct.pack('>H',len(data))+data
with wave.open(src,'rb') as w:
    params=w.getparams(); frames=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
rng=random.Random(0x583da8d4ec19019a)
positions=[]
seen=set()
while len(positions)<len(payload)*8:
    p=rng.randrange(len(frames)//2)
    if p not in seen:
        seen.add(p); positions.append(p)
for i,p in enumerate(positions):
    b=(payload[i//8]>>(7-i%8))&1
    frames[2*p]=(frames[2*p]&254)|b
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(frames)
