import sys,wave,random,hashlib,struct,os
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); audio=bytearray(w.readframes(w.getnframes()))
samples=struct.unpack('<%dh'%(len(audio)//2),audio)
noise=os.urandom(len(samples)*2)
converted=bytearray(len(samples)*3)
for i,v in enumerate(samples):
    x=max(-8388608,min(8388607,v*256+noise[2*i]-noise[2*i+1]))
    converted[3*i:3*i+3]=(x&0xffffff).to_bytes(3,'little')
audio=converted
params=params._replace(sampwidth=3)
payload=secret.encode(); payload=len(payload).to_bytes(2,'big')+payload
mask=hashlib.shake_256(b'audio-dither-v1').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,mask))
r=random.Random(849216703)
positions=r.sample(range(len(audio)//3),32768)
for i in range(len(payload)*8):
    p=positions[i]*3
    audio[p]=(audio[p]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params);w.writeframes(audio)
