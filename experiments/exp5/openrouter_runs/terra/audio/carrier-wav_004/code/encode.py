import sys, wave, random
src,secret,dst=sys.argv[1:]
payload=secret.encode(); data=len(payload).to_bytes(2,'big')+payload
with wave.open(src,'rb') as w:
    params=w.getparams(); frames=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
positions=random.Random(918273645).sample(range(len(frames)//2),len(data)*8)
for k,p in enumerate(positions):
    frames[2*p]=(frames[2*p]&254)|((data[k//8]>>(7-k%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(frames)
