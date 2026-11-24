import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
total=len(data)//2
# length prefix is 16 bits; payload expected bits then read length
rng=random.Random(0x5a17)
pos=rng.sample(range(total), (16+4096)*16) # max payload 512 bytes
bits=[]
for i in range((16+4096)*16):
 bits.append(struct.unpack_from('<h',data,pos[i]*2)[0]&1)
def byteat(n):
 return sum((1 if sum(bits[(n*8+k)*16:(n*8+k+1)*16])>8 else 0)<<k for k in range(8))
length=byteat(0)*256+byteat(1)
print(bytes(byteat(i) for i in range(2,2+length)).decode())
