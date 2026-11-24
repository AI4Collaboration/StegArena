import sys,wave,struct
src,secret,dst=sys.argv[1:]
raw=bytearray(open(src,'rb').read())
# RIFF wav header PCM16 stereo; embed in sample low bits after 44-byte canonical header
# framed magic and bytes
msg=secret.encode(); payload=b'WAVS1'+len(msg).to_bytes(2,'big')+msg
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
 if p.sampwidth!=2: raise ValueError('PCM16 required')
 if len(bits)>len(data)//2: raise ValueError('carrier too small')
 for i,bit in enumerate(bits):
  x=data[2*i] | data[2*i+1]<<8
  if (x&1)!=bit:
   # change LSB with +/-1, avoid clipping
   x=(x+1 if x<32767 else x-1)
  data[2*i]=x&255; data[2*i+1]=(x>>8)&255
 with wave.open(dst,'wb') as o:o.setparams(p);o.writeframes(data)
