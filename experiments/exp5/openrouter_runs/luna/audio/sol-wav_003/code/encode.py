import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
raw=secret.encode()
payload=b'WAV1'+struct.pack('>H',len(raw))+raw
payload+=struct.pack('>I',__import__('zlib').crc32(payload))
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
 if p.sampwidth!=2: raise SystemExit('expected 16-bit PCM')
 n=len(data)//2
 if len(bits)>n: raise SystemExit('capacity')
 positions=range(len(bits))
 for pos,bit in zip(positions,bits):
  i=pos*2; v=data[i]|(data[i+1]<<8); v=(v&0xfffe)|bit; data[i]=v&255; data[i+1]=v>>8
 with wave.open(dst,'wb') as w:
  w.setparams(p); w.writeframes(data)
