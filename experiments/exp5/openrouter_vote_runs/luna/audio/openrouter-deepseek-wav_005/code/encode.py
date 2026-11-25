import sys,wave,hashlib,random
src,secret,dst=sys.argv[1:]
raw=bytearray(open(src,'rb').read()); payload=secret.encode()
with wave.open(src,'rb') as w: count=w.getnframes()*w.getnchannels()
msg=len(payload).to_bytes(2,'big')+payload+hashlib.sha256(payload).digest()[:8]
bits=[(b>>i)&1 for b in msg for i in range(8)]
pos=sorted(random.Random(0x5a17).sample(range(count),len(bits)))
for x,b in zip(pos,bits):
 off=44+2*x; v=int.from_bytes(raw[off:off+2],'little',signed=True); raw[off:off+2]=(v&~1|b).to_bytes(2,'little',signed=True)
open(dst,'wb').write(raw)
