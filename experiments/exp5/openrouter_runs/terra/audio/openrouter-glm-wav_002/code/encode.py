import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
data=struct.pack('>H',len(payload))+payload
with wave.open(src,'rb') as w:
    params=w.getparams(); frames=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit audio required')
indices=random.Random(873421901).sample(range(0,len(frames),2),len(data)*8)
for i,idx in enumerate(indices):
    frames[idx]=(frames[idx]&254)|((data[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(frames)
