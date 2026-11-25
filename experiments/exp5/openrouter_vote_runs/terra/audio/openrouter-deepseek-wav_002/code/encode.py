import sys, wave, random
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
payload=len(payload).to_bytes(2,'big')+payload
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
count=len(data)//2
rng=random.Random(48139857)
# Generate positions independent of message length, for decoding.
positions=rng.sample(range(count), (65537 if count>=65537 else count))
bits=[(byte>>i)&1 for byte in payload for i in range(7,-1,-1)]
if len(bits)>len(positions): raise ValueError('payload too long')
for pos,bit in zip(positions,bits):
    idx=pos*2
    data[idx]=(data[idx]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
