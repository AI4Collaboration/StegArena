import sys,wave,struct

def main():
 src,secret,dst=sys.argv[1:]
 raw=bytes.fromhex(secret.removeprefix('flag{').removesuffix('}')) if secret.startswith('flag{') else secret.encode()
 # encode exact supplied string
 raw=secret.encode()
 with wave.open(src,'rb') as w:
  p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
 if p.sampwidth!=2: raise ValueError('expected 16-bit PCM')
 # data interpreted as little-endian samples; prefix 16-bit length, bitstream MSB first
 payload=struct.pack('>H',len(raw))+raw
 bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
 step=10000
 samples=len(data)//2
 if len(bits)*step>samples: raise ValueError('audio too short')
 for n,bit in enumerate(bits):
  start=n*step; end=start+step
  parity=0
  for j in range(start,end): parity ^= data[2*j]&1
  if parity!=bit:
   j=end-1
   # alter only least significant bit
   data[2*j]^=1
 with wave.open(dst,'wb') as w:
  w.setparams(p); w.writeframes(data)
if __name__=='__main__': main()
