import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth(); data=w.readframes(w.getnframes())
r=random.Random(593783245); seen=set()
def read(n):
 out=bytearray(n)
 for k in range(n*8):
  while True:
   p=r.randrange(len(data)//width)
   if p not in seen: break
  seen.add(p)
  out[k//8]|=(data[p*width]&1)<<(7-k%8)
 return bytes(out)
length=struct.unpack('>I',read(4))[0]
assert length<100000
payload=read(length)
assert zlib.crc32(payload)==struct.unpack('>I',read(4))[0]
print(payload.decode())
