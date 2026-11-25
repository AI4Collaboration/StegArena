import sys,wave,random,hashlib,struct
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); data=w.readframes(p.nframes)
indices=random.Random(491728637).sample(range(len(data)//p.sampwidth),8192)
raw=bytearray(1024)
for j,i in enumerate(indices):raw[j//8]|=(data[i*p.sampwidth]&1)<<(j%8)
mask=hashlib.shake_256(b'wave-dither-v1').digest(len(raw))
raw=bytes(a^b for a,b in zip(raw,mask)); n=struct.unpack('<I',raw[:4])[0]
assert n<=1020
print(raw[4:4+n].decode())
