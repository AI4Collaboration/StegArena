import sys,random,zlib
p=open(sys.argv[1],'rb').read(); i=8; sizes=[]
while i<len(p):
 n=int.from_bytes(p[i:i+4],'big'); t=p[i+4:i+8]; i+=12+n
 if t==b'IDAT': sizes.append(n)
 if t==b'IEND': break
rng=random.Random(88913); bits=''.join(f'{(65536-n)^rng.randrange(128):07b}' for n in sizes if n>=65409)
size=int(bits[:16],2); payload=bytes(int(bits[i:i+8],2) for i in range(16,16+size*8,8))
if payload[0]==1: result='flag{'+payload[1:].hex()+'}'
else: result=zlib.decompress(payload[1:]).decode()
print(result)
