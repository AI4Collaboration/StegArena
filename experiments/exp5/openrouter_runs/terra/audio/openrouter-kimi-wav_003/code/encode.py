import sys, wave, random
src, secret, dst = sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
bits= len(payload).to_bytes(2,'big')+payload
r=random.Random(0x7f6c218ea56d04b3); used=set(); n=len(data)//2
if len(bits)*8>n: raise ValueError('audio too short')
for byte in bits:
    for shift in range(7,-1,-1):
        p=r.randrange(n)
        while p in used: p=r.randrange(n)
        used.add(p); i=2*p
        data[i]=(data[i]&254)|((byte>>shift)&1)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
