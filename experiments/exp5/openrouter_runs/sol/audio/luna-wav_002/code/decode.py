import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth();audio=w.readframes(w.getnframes())
# sample() is prefix stable for small fixed payload sizes on this carrier.
# Reproduce the complete selection for each possible length.
for size in range(1,1025):
 n=(size+10)*8
 if n>len(audio)//width:break
 pos=random.Random(8349051783).sample(range(len(audio)//width),n)
 mask=random.Random(281098435);out=bytearray(n//8)
 for i,p in enumerate(pos):out[i//8]|=((audio[p*width]&1)^mask.getrandbits(1))<<(7-i%8)
 if int.from_bytes(out[:2],'big')!=size:continue
 data=out[2:2+size]
 if hashlib.sha256(data).digest()[:8]==out[-8:]:
  print(data.decode());break
else:raise ValueError('No message')
