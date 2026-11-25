import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
payload=secret.encode()
if len(payload)>65535: raise ValueError('secret too long')
bits=''.join(f'{b:08b}' for b in struct.pack('>H',len(payload))+payload)
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if p.sampwidth!=2: raise ValueError('requires 16-bit WAV')
r=random.Random(9172144)
positions=r.sample(range(len(data)//2),len(bits))
for pos,bit in zip(positions,bits):
 i=pos*2; data[i]=(data[i]&254)|int(bit)
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(data)
