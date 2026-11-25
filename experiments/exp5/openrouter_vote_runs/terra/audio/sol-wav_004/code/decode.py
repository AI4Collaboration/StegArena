import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); data=w.readframes(w.getnframes())
if p.sampwidth != 2: raise ValueError('expected 16-bit PCM')
r=random.Random(87152389); used=set()
def read(n):
 result=bytearray()
 for _ in range(n):
  v=0
  for _ in range(8):
   while True:
    pos=r.randrange(len(data)//2)
    if pos not in used and abs(int.from_bytes(bytes((data[2*pos]&254, data[2*pos+1])), "little", signed=True)) >= 4096: break
   used.add(pos); v=(v<<1)|(data[2*pos]&1)
  result.append(v)
 return result
length=struct.unpack('>H',read(2))[0]
print(read(length).decode('utf-8'))
