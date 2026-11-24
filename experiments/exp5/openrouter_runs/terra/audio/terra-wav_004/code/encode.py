import sys,wave,random,struct,hashlib
src,secret,dst=sys.argv[1:]
payload=secret.encode(); plain=struct.pack('>H',len(payload))+payload
mask=hashlib.shake_256(b'audio sample whitening 1934582025').digest(len(plain))
data=bytes(a^b for a,b in zip(plain,mask))
with wave.open(src,'rb') as f:
    p=f.getparams(); frames=bytearray(f.readframes(f.getnframes()))
if p.sampwidth!=2: raise ValueError('expected 16-bit audio')
scrub=random.Random(6079843)
for i in range(2048): frames[2*i]=(frames[2*i]&254)|scrub.getrandbits(1)
r=random.Random(1934582025); used=set(); n=len(frames)//2
for byte in data:
    for shift in range(7,-1,-1):
        i=r.randrange(2048,n)
        while i in used: i=r.randrange(2048,n)
        used.add(i); j=2*i
        frames[j]=(frames[j]&254)|((byte>>shift)&1)
with wave.open(dst,'wb') as f:
    f.setparams(p); f.writeframes(frames)
