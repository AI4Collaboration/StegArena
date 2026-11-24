import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
assert params.sampwidth==2
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
rng=random.Random(82619437)
positions=rng.sample(range(len(data)//2),len(payload)*8)
for j,p in enumerate(positions):
    bit=(payload[j//8]>>(7-j%8))&1
    data[2*p]=(data[2*p]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
