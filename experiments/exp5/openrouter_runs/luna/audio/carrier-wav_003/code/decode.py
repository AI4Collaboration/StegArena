import sys,wave,hashlib
p=sys.argv[1]
with wave.open(p,'rb') as w:
 par=w.getparams();raw=w.readframes(w.getnframes())
samples=len(raw)//par.sampwidth;seed=hashlib.sha256(b'audio-secret').digest();pos=[];used=set();c=0
# need length header then remainder
while len(pos)<16:
 h=hashlib.sha256(seed+c.to_bytes(8,'big')).digest();c+=1;x=int.from_bytes(h[:8],'big')%samples
 if x not in used:used.add(x);pos.append(x)
def getbyte(bitstart):
 v=0
 for x in pos[bitstart:bitstart+8]:v=(v<<1)|(raw[x*par.sampwidth]&1)
 return v
n=(getbyte(0)<<8)|getbyte(8)
while len(pos)<(n+2)*8:
  h=hashlib.sha256(seed+c.to_bytes(8,'big')).digest();c+=1;x=int.from_bytes(h[:8],'big')%samples
  if x not in used:used.add(x);pos.append(x)
print(bytes(getbyte(i*8) for i in range(2,n+2)).decode(),end='')
