import sys,wave,random,struct,hashlib
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth();data=w.readframes(w.getnframes())
# sample() produces different prefixes for different requested sizes; derive length by fixed size positions
n=len(data)//width
for size in range(1,1025):
 positions=random.Random(9713461).sample(range(n),(size+4)*8)
 head=0
 for p in positions[:32]:head=(head<<1)|(data[p*width]&1)
 mask=hashlib.shake_256(b'audio-dither-v2').digest(size+4)
 head ^= int.from_bytes(mask[:4],'big')
 if head!=size:continue
 out=bytearray()
 for i in range(32,len(positions),8):
  b=0
  for p in positions[i:i+8]:b=(b<<1)|(data[p*width]&1)
  out.append(b)
 out=bytes(a^b for a,b in zip(out,mask[4:]))
 try: print(out.decode());break
 except UnicodeDecodeError:pass
else:raise ValueError('No payload')
