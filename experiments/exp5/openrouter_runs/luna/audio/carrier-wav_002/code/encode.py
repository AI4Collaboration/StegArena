import sys,wave,random,array
src,secret,dst=sys.argv[1:4]
payload=secret.encode(); bits=[(len(payload)>>(15-i))&1 for i in range(16)]+[(b>>(7-i))&1 for b in payload for i in range(8)]
with wave.open(src,'rb') as w:
 params=w.getparams(); a=array.array('h'); a.frombytes(w.readframes(w.getnframes()))
 rng=random.Random(0x6a09e667); pos=list(range(len(a))); rng.shuffle(pos)
 for j,bit in enumerate(bits):
  i=pos[j]
  if a[i]&1 != bit:
   if a[i]==32767:a[i]-=1
   elif a[i]==-32768:a[i]+=1
   else:a[i]+=1 if a[i]<32767 else -1
 with wave.open(dst,'wb') as w:w.setparams(params);w.writeframes(a.tobytes())
