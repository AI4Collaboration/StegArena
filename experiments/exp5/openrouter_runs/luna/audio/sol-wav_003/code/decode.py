import sys,wave,random,struct,zlib
pfile=sys.argv[1]
with wave.open(pfile,'rb') as w:
 p=w.getparams(); d=w.readframes(p.nframes)
n=len(d)//2
# Header gives payload size; read fixed leading 6 bytes first.
pos=range(n)
def getbits(count):
 return [((d[2*x]|(d[2*x+1]<<8))&1) for x in pos[:count]]
def unpack(bits):
 out=bytearray()
 for j in range(0,len(bits)-7,8):
  v=0
  for b in bits[j:j+8]: v=(v<<1)|b
  out.append(v)
 return bytes(out)
h=unpack(getbits(48))
if h[:4]!=b'WAV1': raise SystemExit('no message')
length=int.from_bytes(h[4:6],'big'); total=(6+length+4)*8
body=unpack(getbits(total))
if zlib.crc32(body[:-4])!=int.from_bytes(body[-4:],'big'): raise SystemExit('corrupt')
print(body[6:6+length].decode())
