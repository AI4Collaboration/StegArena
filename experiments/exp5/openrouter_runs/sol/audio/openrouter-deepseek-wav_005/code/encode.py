import sys,wave,random,hashlib

def positions(n):
 r=random.Random(735189124)
 seen=set()
 while True:
  i=r.randrange(n)
  if i not in seen:
   seen.add(i);yield i*2

def mask(n):
 return hashlib.shake_256(b'audio-dither-v1').digest(n)

if __name__=='__main__':
 src,secret,dst=sys.argv[1:]
 with wave.open(src,'rb') as w:
  params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
 payload=secret.encode();payload=len(payload).to_bytes(2,'big')+payload
 payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
 p=positions(len(data)//2)
 for b in payload:
  for k in range(7,-1,-1):
   i=next(p);data[i]=(data[i]&254)|((b>>k)&1)
 with wave.open(dst,'wb') as w:
  w.setparams(params);w.writeframes(data)
