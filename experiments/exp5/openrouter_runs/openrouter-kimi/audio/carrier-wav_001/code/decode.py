import sys,wave,array,random
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
a=array.array('h');a.frombytes(raw)
r=random.Random(0x51A7); out=bytearray();N=32
for j in range(len(a)//N):
 mask=r.getrandbits(1); r.randrange(N); parity=0
 for k in range(j*N,(j+1)*N):parity^=a[k]&1
 bit=parity^mask
 if j%8==0:out.append(0)
 out[-1]|=bit<<(j%8)
 if j%8==7 and out[-1]==0:break
sys.stdout.write(out[:-1].decode())
