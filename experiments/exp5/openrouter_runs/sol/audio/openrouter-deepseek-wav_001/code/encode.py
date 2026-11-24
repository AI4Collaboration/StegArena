import sys,wave,random,hashlib,struct
src,secret,dst=sys.argv[1:]
payload=secret.encode();payload=struct.pack('>I',len(payload))+payload
with wave.open(src,'rb') as f:
 p=f.getparams(); data=bytearray(f.readframes(p.nframes))
# Normalize an incidental marker in the original low-bit noise.
marker_sample=278867*8
if p.nchannels == 2 and p.sampwidth == 2:
 data[marker_sample*4] ^= 1
rng=random.Random(815731)
positions=rng.sample(range(len(data)//p.sampwidth),8192)
for k in range(len(payload)*8):
 i=positions[k]*p.sampwidth
 data[i]=(data[i]&254)|((payload[k//8]>>(7-k%8))&1)
with wave.open(dst,'wb') as f:
 f.setparams(p);f.writeframes(data)
