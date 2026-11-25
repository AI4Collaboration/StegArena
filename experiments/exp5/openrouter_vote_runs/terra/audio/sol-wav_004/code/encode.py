import sys,wave,random,struct
src,secret,out=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if p.sampwidth != 2: raise ValueError('expected 16-bit PCM')
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
payload=struct.pack('>H',len(payload))+payload
r=random.Random(87152389)
used=set()
for i in range(len(payload)*8):
 while True:
  pos=r.randrange(len(data)//2)
  if pos not in used and abs(int.from_bytes(bytes((data[2*pos]&254, data[2*pos+1])), "little", signed=True)) >= 4096: break
 used.add(pos)
 bit=(payload[i//8]>>(7-i%8))&1
 idx=2*pos; data[idx]=(data[idx]&254)|bit
with wave.open(out,'wb') as w:
 w.setparams(p); w.writeframes(data)
