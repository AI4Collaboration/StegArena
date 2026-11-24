#!/usr/bin/env python3
import sys,struct,zlib,random,hashlib
from pathlib import Path
# Import shared PNG reader without running encoder main.
sys.path.insert(0,str(Path(__file__).parent))
from encode import raw_pixels

def main(path):
 d=open(path,'rb').read(); w,h,bpp,pix=raw_pixels(d); n=w*h*bpp
 rng=random.Random('sparse-png-stego-v1'); pos=rng.sample(range(n),40)
 def getbits(count,offset=0):
  vals=[]
  for k in pos[offset:offset+count]:
   row=k//(w*bpp); off=k%(w*bpp); idx=row*(w*bpp+1)+1+off; vals.append(pix[idx]&1)
  return vals
 def pack(bits): return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
 head=pack(getbits(40))
 if head[:3]!=b'SG1': raise ValueError('no message')
 ln=struct.unpack('>H',head[3:5])[0]; total=40+ln*8+32
 # Re-sample exactly as encoder, whose sample length equals total message bits.
 rng=random.Random('sparse-png-stego-v1'); pos=rng.sample(range(n),total)
 bits=getbits(total); msg=pack(bits); payload=msg[5:5+ln]
 if hashlib.sha256(payload).digest()[:4]!=msg[5+ln:9+ln]: raise ValueError('checksum mismatch')
 print(payload.decode())
if __name__=='__main__': main(sys.argv[1])
