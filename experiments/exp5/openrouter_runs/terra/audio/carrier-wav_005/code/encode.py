import sys, wave, random, hashlib
src, secret, dst = sys.argv[1:]
with wave.open(src,'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode(); payload=len(payload).to_bytes(2,'big')+payload
if len(payload)>65535: raise ValueError('message too long')
r=random.Random(0x7f12731094aabde8)
positions=r.sample(range(len(data)//2),65536*8)
mask=hashlib.shake_256(b'audio spread mask v1').digest(len(payload))
for j,pos in enumerate(positions[:len(payload)*8]):
    bit=((payload[j//8]^mask[j//8])>>(7-j%8))&1
    i=pos*2; data[i]=(data[i]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
