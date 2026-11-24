import sys, wave, array, random
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
data=len(payload).to_bytes(2,'big')+payload
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=w.readframes(w.getnframes())
if params.sampwidth!=2: raise ValueError('expected 16-bit PCM')
samples=array.array('h'); samples.frombytes(raw)
if sys.byteorder!='little': samples.byteswap()
# Remove the pre-existing sequential STEG payload in the supplied source.
if bytes(sum((samples[i*8+j]&1)<<(7-j) for j in range(8)) for i in range(4)) == b'STEG':
    length=int.from_bytes(bytes(sum((samples[i*8+j]&1)<<(7-j) for j in range(8)) for i in range(4,8)), 'big')
    scrub=random.Random(9876413)
    for i in range(min((8+length)*8,len(samples))):
        samples[i]=(samples[i]&~1)|scrub.randrange(2)
bits=[(b>>i)&1 for b in data for i in range(7,-1,-1)]
rng=random.Random(87123451657)
indices=[]
used=set()
while len(indices)<len(bits):
    i=rng.randrange(len(samples))
    if i not in used:
        used.add(i); indices.append(i)
for idx,bit in zip(indices,bits): samples[idx]=(samples[idx]&~1)|bit
if sys.byteorder!='little': samples.byteswap()
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(samples.tobytes())
