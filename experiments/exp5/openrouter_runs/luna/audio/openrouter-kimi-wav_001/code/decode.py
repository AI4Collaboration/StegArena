import sys,wave,struct,zlib
with wave.open(sys.argv[1],'rb') as w:
 raw=w.readframes(w.getnframes()); width=w.getsampwidth()
if width!=2: raise ValueError('16-bit WAV required')
v=struct.unpack('<%dh'%(len(raw)//2),raw)
def getbyte(k):
 out=0
 for i in range(8):
  out=(out<<1)|((v[(k*8+i)*2]&1)^(v[(k*8+i)*2+1]&1))
 return out
head=bytes(getbyte(i) for i in range(8))
if head[:4]!=b'WAVX': raise ValueError('no message')
n=struct.unpack('>I',head[4:])[0]
b=bytes(getbyte(8+i) for i in range(n)); crc=bytes(getbyte(8+n+i) for i in range(4))
if struct.unpack('>I',crc)[0]!=zlib.crc32(b): raise ValueError('checksum mismatch')
print(b.decode(),end='')
