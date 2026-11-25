import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
# random.sample output depends on requested count, so reproduce candidate lengths
for n in range(1,1025):
 r=random.Random(783418221); inds=r.sample(range(len(data)//2),(n+8)*8)
 def getbyte(j):
  v=0
  for i in inds[j*8:j*8+8]:v=(v<<1)|(data[2*i]&1)
  return v
 head=bytes(getbyte(j) for j in range(4))
 if struct.unpack('>I',head)[0]!=n:continue
 msg=bytes(getbyte(j) for j in range(n+8));s=msg[4:-4]
 if zlib.crc32(s)==struct.unpack('>I',msg[-4:])[0]:
  print(s.decode());break
else: raise ValueError('No message')
