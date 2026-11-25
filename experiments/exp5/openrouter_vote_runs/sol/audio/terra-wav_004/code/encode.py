import sys,wave,random,hashlib,struct
src,secret,out=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(min(w.getnframes(),w.getframerate()*20)))
noise=random.Random(91734).randbytes(len(data)//2)
for k,b in enumerate(noise): data[k*2]=(data[k*2]&254)|(b&1)
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
mask=hashlib.shake_256(b'audio-payload-v1').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,mask))
rng=random.Random(7319237)
positions=rng.sample(range(len(data)//params.sampwidth),len(payload)*8)
for i,pos in enumerate(positions):
    j=pos*params.sampwidth
    data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(out,'wb') as w:
    w.setparams(params); w.writeframes(data)
