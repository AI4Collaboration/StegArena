import sys,struct,random,hashlib
src,secret,dst=sys.argv[1:]
b=bytearray(open(src,'rb').read())
# Store a length-prefixed UTF-8 message in the least significant bits of audio samples.
# Changes at most one quantization unit per modified sample.
raw=secret.encode(); payload=struct.pack('>H',len(raw))+raw
bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]
pos=12; start=None; size=None
while pos+8<=len(b):
 tag=b[pos:pos+4]; n=struct.unpack_from('<I',b,pos+4)[0]
 if tag==b'data': start=pos+8; size=n; break
 pos+=8+n+(n&1)
if start is None or size<len(bits)*2: raise SystemExit('insufficient audio')
# Scatter bits across the full recording using a deterministic permutation.
rng=random.Random(73421)
slots=list(range(size//2)); rng.shuffle(slots)
for i,bit in enumerate(bits):
 j=start+2*slots[i]; b[j]=(b[j]&254)|bit
open(dst,'wb').write(b)
