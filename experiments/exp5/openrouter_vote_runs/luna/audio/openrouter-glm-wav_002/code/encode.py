import sys,struct,random
src,secret,dst=sys.argv[1:]
b=bytearray(open(src,'rb').read())
if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not wav')
i=12; off=None; size=0
while i+8<=len(b):
 tag=b[i:i+4]; n=struct.unpack_from('<I',b,i+4)[0]
 if tag==b'data': off=i+8;size=n;break
 i+=8+n+(n&1)
if off is None: raise ValueError('no audio data')
raw=secret.encode(); payload=struct.pack('>H',len(raw))+raw
bits=[(v>>q)&1 for v in payload for q in range(7,-1,-1)]
count=size//2
if len(bits)>count: raise ValueError('audio too short')
r=random.Random(39484722); positions=r.sample(range(count),count)[:len(bits)]
for pos,bit in zip(positions,bits):
 j=off+2*pos; v=b[j]|(b[j+1]<<8);v=(v&0xfffe)|bit;b[j]=v&255;b[j+1]=v>>8
open(dst,'wb').write(b)
