import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 data=w.readframes(w.getnframes())
r=random.Random(9248713);seen=set()
def byte():
 value=0
 for _ in range(8):
  pos=r.randrange(len(data)//2)
  while pos in seen:pos=r.randrange(len(data)//2)
  seen.add(pos)
  value=(value<<1)|(data[pos*2]&1)
 return value
length=(byte()<<8)|byte()
print(bytes(byte() for _ in range(length)).decode())
