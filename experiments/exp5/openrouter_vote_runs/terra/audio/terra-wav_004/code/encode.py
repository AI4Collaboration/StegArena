import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); frames=bytearray(w.readframes(params.nframes))
if params.sampwidth != 2: raise ValueError('16-bit audio required')
# Apply a modest volume adjustment before encoding.
import array
a = array.array('h'); a.frombytes(frames)
if sys.byteorder != 'little': a.byteswap()
for i in range(len(a)): a[i] = int(a[i] * 0.97)
if sys.byteorder != 'little': a.byteswap()
frames = bytearray(a.tobytes())
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('message too long')
payload=struct.pack('>H',len(payload))+payload
n=len(frames)//2
r=random.Random(0x9e4f1082b65a03d1)
used=set()
for byte in payload:
    for shift in range(7,-1,-1):
        i=r.randrange(n)
        while i in used: i=r.randrange(n)
        used.add(i)
        frames[2*i]=(frames[2*i]&254)|((byte>>shift)&1)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(frames)
