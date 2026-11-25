import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
positions=random.Random(91872583).sample(range(len(data)//2),8192)
def get(n):
 out=bytearray(n)
 for i in range(n*8): out[i//8]|=(data[positions[i]*2]&1)<<(7-i%8)
 return bytes(out)
n=struct.unpack('>H',get(2))[0]
p=get(n+6); b=p[2:2+n]
assert zlib.crc32(b)==struct.unpack('>I',p[-4:])[0]
print(b.decode())
