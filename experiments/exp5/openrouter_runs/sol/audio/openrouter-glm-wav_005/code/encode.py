import sys,wave,random,hashlib,os
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as f:
 p=f.getparams(); audio=bytearray(f.readframes(p.nframes))
noise=os.urandom(len(audio)//p.sampwidth)
for i,b in enumerate(noise):
 offset=i*p.sampwidth
 val=int.from_bytes(audio[offset:offset+2],"little",signed=True)
 if abs(val)>32: audio[offset]=(audio[offset]&254)|(b&1)
 else: audio[offset]=audio[offset]&254
payload=secret.encode(); payload=len(payload).to_bytes(4,'big')+payload
rng=random.Random(7391248201)
positions=rng.sample(range(len(audio)//p.sampwidth),len(payload)*8)
for j,pos in enumerate(positions):
 bit=(payload[j//8]>>(7-j%8))&1
 offset=pos*p.sampwidth
 audio[offset]=(audio[offset]&254)|bit
with wave.open(dst,'wb') as f:
 f.setparams(p); f.writeframes(audio)
