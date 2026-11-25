import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as f:
    params=f.getparams(); data=bytearray(f.readframes(f.getnframes()))
payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload
positions=random.Random(85170921).sample(range(len(data)//2),len(payload)*8)
for i,p in enumerate(positions):
    bit=(payload[i//8]>>(7-i%8))&1
    data[p*2]=(data[p*2]&254)|bit
with wave.open(dst,'wb') as f:
    f.setparams(params);f.writeframes(data)
