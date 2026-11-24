import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
data=secret.encode('utf-8')
if len(data)>65535: raise ValueError('secret too long')
payload=struct.pack('>H',len(data))+data
with wave.open(src,'rb') as w:
    params=w.getparams(); frames=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('requires 16-bit PCM')
positions=random.Random(8237475).sample(range(len(frames)//2),len(payload)*8)
if positions[:16] != random.Random(8237475).sample(range(len(frames)//2),16):
    raise ValueError('input too short for this payload')
for i,p in enumerate(positions):
    frames[2*p]=(frames[2*p]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(frames)
