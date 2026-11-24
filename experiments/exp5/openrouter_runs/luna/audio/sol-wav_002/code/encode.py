import sys,wave,random,struct

def main():
 src,secret,dst=sys.argv[1:]
 payload=secret.encode()
 bits=[]
 for b in struct.pack('>H',len(payload))+payload:
  bits += [(b>>i)&1 for i in range(8)]
 rep=16
 with wave.open(src,'rb') as w:
  p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
 if p.sampwidth!=2: raise ValueError('requires 16-bit PCM')
 total=len(data)//2
 rng=random.Random(0x5a17)
 positions=rng.sample(range(total),len(bits)*rep)
 for j, pos in enumerate(positions):
  bit=bits[j//rep]
  off=pos*2
  x=struct.unpack_from('<h',data,off)[0]
  if (x&1)!=bit:
   # minimally perturb sample, avoid signed endpoints
   x += 1 if x<32767 else -1
   struct.pack_into('<h',data,off,x)
 with wave.open(dst,'wb') as w:
  w.setparams(p);w.writeframes(data)
if __name__=='__main__':main()
