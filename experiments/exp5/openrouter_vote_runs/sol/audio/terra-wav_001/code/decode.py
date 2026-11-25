import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:a=w.readframes(w.getnframes())
# sample sequence for random.sample depends on requested size, so use fixed capacity
# Derive the secret length from a bounded search over payload lengths.
for n in range(1,1025):
 pos=random.Random(92853170).sample(range(len(a)//2),(n+2)*8)
 raw=bytearray(n+2)
 for i,k in enumerate(pos):raw[i//8]|=(a[2*k]&1)<<(7-i%8)
 mask=random.Random(37593845);raw=bytes(v^mask.randrange(256) for v in raw)
 if int.from_bytes(raw[:2],'big')==n:
  try:s=raw[2:].decode()
  except UnicodeDecodeError:continue
  print(s);break
else:raise ValueError('No message')
