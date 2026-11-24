import sys, wave, array, hashlib, random
src, secret, dst = sys.argv[1:4]
data=secret.encode(); payload=b'STG2'+len(data).to_bytes(2,'big')+data
stream=hashlib.shake_256(b'audio-spread-spectrum-v2').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,stream))
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
with wave.open(src,'rb') as w: params=w.getparams(); raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
L=16384; AMP=128; channels=params.nchannels
assert len(bits)*L*channels <= len(a)
for k,bit in enumerate(bits):
    rng=random.Random(hashlib.sha256(b'pn-v2'+k.to_bytes(4,'big')).digest())
    sign=1 if bit else -1; off=k*L*channels
    for j in range(L):
        i=off+j*channels
        a[i]=max(-32768,min(32767,a[i]+AMP*sign*(1 if rng.getrandbits(1) else -1)))
with wave.open(dst,'wb') as w: w.setparams(params); w.writeframes(a.tobytes())
