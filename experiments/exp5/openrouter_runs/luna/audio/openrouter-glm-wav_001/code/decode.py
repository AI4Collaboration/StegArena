import sys,wave
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
def getbyte(i):
 v=0
 for bit in range(8): v=(v<<1)|(raw[2*(i*8+bit)]&1)
 return v
n=int.from_bytes(bytes(getbyte(i) for i in range(4)),'big')
if n>10000: raise ValueError('invalid message')
print(bytes(getbyte(4+i) for i in range(n)).decode(),end='')
