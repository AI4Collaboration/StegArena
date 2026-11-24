import sys,wave,struct
src,secret,dst=sys.argv[1:]
b=secret.encode()
# fixed magic, byte length, payload, CRC
import zlib
msg=b'WAVX'+struct.pack('>I',len(b))+b+struct.pack('>I',zlib.crc32(b))
bits=[(v>>(7-i))&1 for v in msg for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if p.sampwidth!=2: raise ValueError('16-bit WAV required')
vals=list(struct.unpack('<%dh'%(len(raw)//2),raw))
if len(bits)*2>len(vals): raise ValueError('too short')
for i,bit in enumerate(bits):
 a,bv=2*i,2*i+1
 if ((vals[a]&1) ^ (vals[bv]&1)) != bit:
  # alter sample of smaller magnitude to minimize perceptual change
  j=a if abs(vals[a])<=abs(vals[bv]) else bv
  vals[j] += 1 if vals[j]<32767 else -1
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(struct.pack('<%dh'%len(vals),*vals))
