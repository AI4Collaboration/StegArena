import sys,wave,struct
src,message,out=sys.argv[1:]; data=message.encode(); bits=[(b>>(7-i))&1 for b in struct.pack('>I',len(data))+data for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
n=len(raw)//2
# Header has a fixed known grid; body is spread across remaining samples.
for j,bit in enumerate(bits[:32]):
 k=2*(j*1000); v=raw[k]|raw[k+1]<<8; v=(v&0xfffe)|bit; raw[k]=v&255; raw[k+1]=v>>8
body=bits[32:]
for j,bit in enumerate(body):
 pos=32000+(j*(n-32000)//len(body)); k=2*pos; v=raw[k]|raw[k+1]<<8; v=(v&0xfffe)|bit; raw[k]=v&255; raw[k+1]=v>>8
with wave.open(out,'wb') as w: w.setparams(p); w.writeframes(raw)
