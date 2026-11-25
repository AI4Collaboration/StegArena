#!/usr/bin/env python3
import sys,wave,struct,hashlib
STRIDE=1024
OFFSET=8192

def main():
 if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
 src,secret,dst=sys.argv[1:]
 payload=secret.encode(); body=struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:4]
 bits=[(b>>(7-j))&1 for b in body for j in range(8)]
 with wave.open(src,'rb') as w:
  params=w.getparams()
  if params.sampwidth!=2 or params.comptype!='NONE': raise ValueError('16-bit PCM WAV required')
  raw=bytearray(w.readframes(params.nframes))
 if len(bits)*STRIDE+OFFSET>=len(raw)//2: raise ValueError('audio too short')
 for i,bit in enumerate(bits):
  pos=2*(OFFSET+i*STRIDE); value=struct.unpack_from('<h',raw,pos)[0]
  if (value&1)!=bit:
   value=value+1 if value<32767 else value-1
   struct.pack_into('<h',raw,pos,value)
 with wave.open(dst,'wb') as w:w.setparams(params);w.writeframes(raw)
if __name__=='__main__':main()
