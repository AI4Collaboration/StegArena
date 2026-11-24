import sys,wave,random,struct,os
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); a=bytearray(w.readframes(w.getnframes()))
eligible=[i for i in range(len(a)//2) if abs(struct.unpack_from("<h",a,i*2)[0]//2)>=128]
noise=os.urandom(len(a)//p.sampwidth)
for i,v in enumerate(noise):
 k=i*p.sampwidth
 a[k]=(a[k]&254)|((v&1) if abs(struct.unpack_from("<h",a,k)[0]//2)>=128 else 0)
b=secret.encode(); payload=struct.pack('>I',len(b))+b
positions=random.Random(423197).sample(eligible,8192)
for j,pos in enumerate(positions[:len(payload)*8]):
 bit=(payload[j//8]>>(7-j%8))&1
 k=pos*p.sampwidth
 a[k]=(a[k]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(a)
