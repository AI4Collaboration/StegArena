import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth();data=w.readframes(w.getnframes())
def read(count):
 positions=random.Random(17298031).sample(range(len(data)//width),count*8)
 out=bytearray()
 for i in range(0,len(positions),8):
  value=0
  for pos in positions[i:i+8]:value=(value<<1)|(data[pos*width]&1)
  out.append(value)
 return out
n=int.from_bytes(read(2),'big')
print(read(n+2)[2:].decode())
