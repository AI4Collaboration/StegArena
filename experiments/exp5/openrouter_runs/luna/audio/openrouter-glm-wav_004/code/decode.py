import sys,wave
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
def bit(k):
 vals=[]
 for rep in range(2):
  s=(k*2+rep)*8; v=0
  for j in range(s,s+8): v^=raw[j*2]&1
  vals.append(v)
 return vals[0]
def get(pos,n):
 out=bytearray()
 for k in range(n):
  x=0
  for b in range(pos+k*8,pos+(k+1)*8): x=(x<<1)|bit(b)
  out.append(x)
 return bytes(out)
n=int.from_bytes(get(0,2),'big'); print(get(16,n).decode(),end='')
