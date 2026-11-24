import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as f:
 width=f.getsampwidth();data=f.readframes(f.getnframes())
positions=random.Random(815731).sample(range(len(data)//width),8192)
def read(start,n):
 out=bytearray(n)
 for k in range(n*8):out[k//8]|=(data[positions[start+k]*width]&1)<<(7-k%8)
 return bytes(out)
n=struct.unpack('>I',read(0,4))[0]
print(read(32,n).decode())
