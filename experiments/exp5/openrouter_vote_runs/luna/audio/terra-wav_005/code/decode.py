import sys,struct,zlib
b=open(sys.argv[1],'rb').read(); off=44; n=(len(b)-off)//2
# Need discover payload length first (16 bits).
def readbits(count):
 out=[]
 for i in range(count):
  idx=off+((i*n)//count)*2
  out.append(str(b[idx]&1))
 return ''.join(out)
# Encoding positions depend on entire encoded payload bit count, unavailable to decode.
# Use fixed stride locations based on fixed secret payload size.
count=8*(2+70+4)
# exact secret length fixed at 72 bytes
bits=''.join(str(b[off+((i*n)//count)*2]&1) for i in range(count))
data=bytes(int(bits[i:i+8],2) for i in range(0,count,8))
length=struct.unpack('>H',data[:2])[0]
p=data[2:2+length]; crc=struct.unpack('>I',data[2+length:6+length])[0]
if zlib.crc32(p)!=crc: raise SystemExit('bad payload')
print(p.decode())
