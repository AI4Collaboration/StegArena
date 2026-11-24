import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth(); a=w.readframes(w.getnframes())
n=1024
positions=random.Random(423197).sample([i for i in range(len(a)//2) if abs(struct.unpack_from("<h",a,i*2)[0]//2)>=128],n*8)
b=bytearray(n)
for j,pos in enumerate(positions): b[j//8]|=(a[pos*width]&1)<<(7-j%8)
length=int.from_bytes(b[:4],'big')
print(bytes(b[4:4+length]).decode())
