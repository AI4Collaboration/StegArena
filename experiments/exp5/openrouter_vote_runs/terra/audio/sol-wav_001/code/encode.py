import sys,wave,random,struct,hashlib
src,secret,dst=sys.argv[1:]
payload=secret.encode(); data=struct.pack('>I',len(payload))+payload
mask=hashlib.shake_256(b'audio message masking v1').digest(len(data)); data=bytes(a^b for a,b in zip(data,mask))
with wave.open(src,'rb') as w:
    params=w.getparams(); audio=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
n=len(audio)//2
rng=random.Random(457324583)
noise=rng.randbytes(n)
new=bytearray(n*3)
new[0::3]=noise
new[1::3]=audio[0::2]
new[2::3]=audio[1::2]
audio=new
rng=random.Random(764121829); seen=set()
for i in range(len(data)*8):
    p=rng.randrange(n)
    while p in seen: p=rng.randrange(n)
    seen.add(p)
    audio[3*p]=(audio[3*p]&254)|((data[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w: w.setparams(params); w.setsampwidth(3); w.writeframes(audio)
