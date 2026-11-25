import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
payload = secret.encode('utf-8')
if len(payload)>65535: raise ValueError('message too long')
data = struct.pack('>H',len(payload))+payload
with wave.open(src,'rb') as w:
    params=w.getparams(); audio=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('requires 16-bit PCM')
rng=random.Random(238846125)
positions=[]
seen=set()
while len(positions)<len(data)*8:
    p=rng.randrange(len(audio)//2)
    if p not in seen:
        seen.add(p); positions.append(p)
for i,p in enumerate(positions):
    bit=(data[i//8]>>(7-i%8))&1
    audio[p*2]=(audio[p*2]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(audio)
