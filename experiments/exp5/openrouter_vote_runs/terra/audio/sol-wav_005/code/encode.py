import sys, wave, random, audioop
src, secret, dst = sys.argv[1:]
b = secret.encode('utf-8')
if len(b)>65535: raise ValueError('secret too long')
payload = len(b).to_bytes(2,'big')+b
with wave.open(src,'rb') as f:
    params=f.getparams(); frames=bytearray(f.readframes(f.getnframes()))
if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
frames=bytearray(audioop.mul(frames,2,0.97))
rng=random.Random(92711804)
indices=[]
seen=set()
while len(indices)<len(payload)*8:
    idx=rng.randrange(len(frames)//2)
    if idx not in seen:
        seen.add(idx); indices.append(idx)
for k,idx in enumerate(indices):
    bit=(payload[k//8]>>(7-k%8))&1
    pos=idx*2
    frames[pos]=(frames[pos]&254)|bit
with wave.open(dst,'wb') as f:
    f.setparams(params); f.writeframes(frames)
