import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
rng=random.Random(902347)
for i in range(0,8192,2): data[i]=(data[i]&254)|rng.getrandbits(1)
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
positions=random.Random(61590431).sample(range(len(data)//2),32768)
if len(payload)*8>len(positions): raise ValueError('too long')
for k in range(len(payload)*8):
    i=positions[k]*2
    data[i]=(data[i]&254)|((payload[k//8]>>(7-k%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params);w.writeframes(data)
