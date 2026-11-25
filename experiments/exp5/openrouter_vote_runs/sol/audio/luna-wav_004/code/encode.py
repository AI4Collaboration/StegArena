import sys,wave,random,struct,hashlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=bytes.fromhex(secret[5:-1])
rng=random.Random(831771)
positions=rng.sample(range(len(data)//2),min(32768,len(data)//2))
for i,pos in enumerate(positions[:len(payload)*8]):
    data[2*pos]=(data[2*pos]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params);w.writeframes(data)
