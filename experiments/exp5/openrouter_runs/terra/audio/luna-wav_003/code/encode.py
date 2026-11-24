import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
bits=''.join(f'{b:08b}' for b in struct.pack('>H',len(payload))+payload)
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
n=len(data)//2
indices=random.Random(284751903).sample(range(n),len(bits))
for i,bit in zip(indices,bits):
    p=2*i
    data[p]=(data[p]&254)|int(bit)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
