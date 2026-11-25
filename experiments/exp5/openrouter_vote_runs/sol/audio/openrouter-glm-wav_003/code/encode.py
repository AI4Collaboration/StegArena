import sys,wave,random,hashlib,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
mask=hashlib.shake_256(b'pcm-rounding-v2').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,mask))
positions=random.Random(9281437).sample(range(len(data)//params.sampwidth),len(payload)*8)
for i,p in enumerate(positions):
    j=p*params.sampwidth
    data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params);w.writeframes(data)
