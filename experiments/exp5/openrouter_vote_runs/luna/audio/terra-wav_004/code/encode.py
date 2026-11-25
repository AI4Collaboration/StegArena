import sys,wave,random

def main():
 src,secret,dst=sys.argv[1:4]
 with wave.open(src,'rb') as w:
  p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
 if p.sampwidth != 2: raise ValueError('requires 16-bit PCM')
 payload=secret.encode(); data=len(payload).to_bytes(2,'big')+payload
 bits=[(b>>i)&1 for b in data for i in range(7,-1,-1)]
 # Spread locations evenly through all individual 16-bit samples, with a fixed keyed permutation.
 n=len(raw)//2
 rng=random.Random(0x534741)
 slots=sorted(rng.sample(range(n),len(bits)))
 for pos,bit in zip(slots,bits):
  off=pos*2
  v=int.from_bytes(raw[off:off+2],'little',signed=True)
  if (v&1)!=bit:
   v += 1 if v<32767 else -1
   raw[off:off+2]=int(v).to_bytes(2,'little',signed=True)
 with wave.open(dst,'wb') as w:
  w.setparams(p);w.writeframes(raw)
if __name__=='__main__': main()
