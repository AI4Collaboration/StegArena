import sys, wave, random, struct
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
bits=''.join(f'{b:08b}' for b in struct.pack('>H',len(payload))+payload)
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
rng=random.Random(82933109)
positions=rng.sample(range(len(data)//2),len(bits))
for pos,bit in zip(positions,bits):
    i=pos*2; data[i]=(data[i]&254)|int(bit)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
