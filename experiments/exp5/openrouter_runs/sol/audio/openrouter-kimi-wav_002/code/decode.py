import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
 data=w.readframes(w.getnframes())
def read(n):
 locations=random.Random(619275301).sample(range(len(data)//2),n*8)
 bits=[data[2*i]&1 for i in locations]
 return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
n=struct.unpack('>I',read(4))[0]
print(read(4+n)[4:].decode())
