import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); raw=w.readframes(p.nframes)
n=len(raw)//2;r=random.Random(0x51A7E)
inds=r.sample(range(n),8*1024)
bits=[]
for ix in inds:
 x=int.from_bytes(raw[2*ix:2*ix+2],'little',signed=True);bits.append(x&1)
bs=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
start=bs.find(b'WAVMSG01')
if start<0: raise SystemExit('message not found')
o=start+8; size=int.from_bytes(bs[o:o+2],'big'); print(bs[o+2:o+2+size].decode(),end='')
