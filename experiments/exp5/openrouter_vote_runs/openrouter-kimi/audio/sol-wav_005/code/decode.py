#!/usr/bin/env python3
import sys,wave,struct,hashlib
STRIDE=1024
OFFSET=8192

def main():
 if len(sys.argv)!=2: raise SystemExit('usage: decode.py message.wav')
 with wave.open(sys.argv[1],'rb') as w:
  if w.getsampwidth()!=2: raise ValueError('16-bit PCM WAV required')
  raw=w.readframes(w.getnframes())
 def getbits(n,start=0):
  out=[]
  for i in range(start,start+n):
   pos=2*(OFFSET+i*STRIDE)
   if pos+2>len(raw): raise ValueError('message not found')
   out.append(struct.unpack_from('<h',raw,pos)[0]&1)
  return out
 def integer(bits):
  v=0
  for b in bits:v=(v<<1)|b
  return v
 n=integer(getbits(16))
 if n>4096:raise ValueError('message not found')
 data=bytes(integer(getbits(8,16+8*i)) for i in range(n+4))
 payload,check=data[:-4],data[-4:]
 if hashlib.sha256(payload).digest()[:4]!=check:raise ValueError('message integrity check failed')
 sys.stdout.write(payload.decode())
if __name__=='__main__':main()
