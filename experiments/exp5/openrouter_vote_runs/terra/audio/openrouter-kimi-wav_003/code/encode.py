import sys, wave, random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
payload=len(payload).to_bytes(2,'big')+payload
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
n=len(data)//params.sampwidth
if len(bits)>n: raise ValueError('audio too short')
rng=random.Random(73190461)
# Sample indices from a deterministic random permutation prefix, allowing streaming decoding.
used=set()
for bit in bits:
    idx=rng.randrange(n)
    while idx in used: idx=rng.randrange(n)
    used.add(idx)
    p=idx*params.sampwidth
    data[p]=(data[p]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
