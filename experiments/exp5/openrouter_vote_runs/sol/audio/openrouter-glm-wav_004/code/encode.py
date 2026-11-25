import sys,wave,random,hashlib,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
msg=secret.encode(); payload=struct.pack('>I',len(msg))+msg
rng=random.Random(917240581)
positions=rng.sample(range(len(data)//2),8192)
mask=hashlib.shake_256(b'audio-dither-v1').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,mask))
for j in range(len(payload)*8):
    i=2*positions[j];data[i]=(data[i]&254)|((payload[j//8]>>(j%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params);w.writeframes(data)
