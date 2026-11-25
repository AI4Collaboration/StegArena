import sys,wave,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); audio=bytearray(w.readframes(p.nframes))
if secret.startswith('flag{') and secret.endswith('}'):
 try: payload=b'\x01'+bytes.fromhex(secret[5:-1])
 except ValueError: payload=b'\x00'+secret.encode()
else: payload=b'\x00'+secret.encode()
data=len(payload).to_bytes(2,'big')+payload
r=random.Random(91874653); used=set()
for i in range(len(data)*8):
 pos=r.randrange(len(audio)//2)
 while pos in used: pos=r.randrange(len(audio)//2)
 used.add(pos);j=pos*2;bit=(data[i//8]>>(7-i%8))&1
 audio[j]=(audio[j]&254)|bit
with wave.open(dst,'wb') as w: w.setparams(p);w.writeframes(audio)
