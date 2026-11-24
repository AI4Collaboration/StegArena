import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
rng=random.Random(786252)
for j in range(0, min(len(data),32768),2):data[j]=(data[j]&254)|rng.getrandbits(1)
msg=secret.encode(); payload=struct.pack('>H',len(msg))+msg
positions=random.Random(4912837).sample(range(len(data)//2),8192)
for i in range(len(payload)*8):
 j=positions[i]*2; data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
