import sys,wave,struct
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); raw=w.readframes(w.getnframes())
stride=4096
def bit(j): return struct.unpack_from('<h',raw,j*stride*2)[0]&1
n=int(''.join(str(bit(i)) for i in range(16)),2)
out=bytearray()
for j in range(n):
 v=0
 for k in range(8): v=(v<<1)|bit(16+j*8+k)
 out.append(v)
print(out.decode())
