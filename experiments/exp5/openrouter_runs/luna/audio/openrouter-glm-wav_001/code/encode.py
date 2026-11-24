import sys,wave
inp,secret,out=sys.argv[1:]
b=secret.encode()
# header length 4 bytes then payload
bits=[]
for x in len(b).to_bytes(4,'big')+b:
 for i in range(7,-1,-1): bits.append((x>>i)&1)
with wave.open(inp,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth!=2: raise ValueError('need 16 bit')
if len(bits)>len(raw)//2: raise ValueError('capacity')
for i,bit in enumerate(bits):
 j=2*i
 raw[j]=(raw[j]&0xfe)|bit
with wave.open(out,'wb') as w:
 w.setparams(p);w.writeframes(raw)
