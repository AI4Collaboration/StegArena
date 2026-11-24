import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
assert params.sampwidth == 2
payload=secret.encode()
payload=struct.pack('>I',len(payload))+payload
positions=random.Random(80172539).sample(range(len(data)//2), (4+70)*8)
assert len(payload)==74
for n,pos in enumerate(positions):
    bit=(payload[n//8]>>(7-n%8))&1
    data[2*pos]=(data[2*pos]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
