import sys, wave, random
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
data=len(payload).to_bytes(2,'big')+payload
with wave.open(src,'rb') as f:
    params=f.getparams(); samples=bytearray(f.readframes(f.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
bits=[(b >> (7-i)) & 1 for b in data for i in range(8)]
positions=random.Random(783452109).sample(range(len(samples)//2),len(bits))
for p, bit in zip(positions,bits):
    j=2*p; samples[j]=(samples[j]&254)|bit
with wave.open(dst,'wb') as f:
    f.setparams(params); f.writeframes(samples)
