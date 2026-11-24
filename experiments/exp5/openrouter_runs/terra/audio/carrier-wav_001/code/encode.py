import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
data=struct.pack('>H',len(payload))+payload
with wave.open(src,'rb') as w:
    params=w.getparams(); frames=bytearray(w.readframes(w.getnframes()))
if params.sampwidth!=2: raise ValueError('16-bit WAV required')
rng=random.Random(0x5a4312d76b34)
positions=[]
used=set()
while len(positions)<len(data)*8:
    p=rng.randrange(len(frames)//2)
    if p not in used:
        used.add(p); positions.append(p)
for i,pos in enumerate(positions):
    bit=(data[i//8]>>(7-i%8))&1
    frames[2*pos]=(frames[2*pos]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(frames)
