import sys,wave,struct
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); data=w.readframes(w.getnframes())
step=10000
samples=len(data)//2

def bits(n):
 for k in range(n):
  parity=0
  for j in range(k*step,(k+1)*step): parity ^= data[2*j]&1
  yield parity

def bytes_from(bits):
 out=bytearray()
 for i in range(0,len(bits),8):
  b=0
  for x in bits[i:i+8]: b=(b<<1)|x
  out.append(b)
 return bytes(out)
length=struct.unpack('>H',bytes_from(list(bits(16))))[0]
print(bytes_from(list(bits((2+length)*8)))[2:].decode(),end='')
