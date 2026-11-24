import sys,wave,struct,random,hashlib
src,secret,dst=sys.argv[1:]
payload=secret.encode()
# length prefix + bytes
msg=len(payload).to_bytes(2,'big')+payload
bits=[(b>>i)&1 for b in msg for i in range(7,-1,-1)]
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if params.sampwidth!=2: raise ValueError('expected 16-bit PCM')
# Spread each encoded bit over a large, deterministic collection of widely distributed samples.
ns=len(raw)//2
rng=random.Random(918273645)
needed=len(bits)*3
positions=rng.sample(range(ns),needed)
for i,bit in enumerate(bits):
    for j in range(3):
        q=positions[i*3+j]*2
        v=struct.unpack_from('<h',raw,q)[0]
        if (v&1)!=bit:
            # alter by one while avoiding clipping
            if v==32767: v-=1
            elif v==-32768: v+=1
            else: v += 1 if v<0 else -1
            struct.pack_into('<h',raw,q,v)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(raw)
