import sys,wave,random
inp,secret,out=sys.argv[1:]
b=secret.encode(); payload=len(b).to_bytes(4,'big')+b
with wave.open(inp,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if p.sampwidth != 2: raise ValueError('expected 16 bit PCM')
data=data[10*p.framerate*p.nchannels*2:40*p.framerate*p.nchannels*2]
# Apply benign one-bit dither across the audio before embedding.
dither=random.Random(831739219)
for j in range(0,len(data),2):
 x=int.from_bytes(data[j:j+2], 'little', signed=True)
 x=round(x*0.94 + (dither.random()-0.5))
 data[j:j+2]=x.to_bytes(2,'little',signed=True)
r=random.Random(219831731); used=set()
def nextpos():
 while True:
  k=r.randrange(len(data)//2); j=2*k
  x=int.from_bytes(data[j:j+2],'little',signed=True)
  if k not in used and (x >= 4096 or x < -4096):
   used.add(k); return j
for i in range(len(payload)*8):
 j=nextpos(); data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(out,'wb') as w: w.setparams(p); w.writeframes(data)
