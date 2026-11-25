import sys
lines=open(sys.argv[1]).read().splitlines()
bits=''.join(format(len(x)%4,'02b') for x in lines if len(x)>=50)
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
n=int.from_bytes(b[:2],'big');d=b[2:2+n]
print('flag{'+d[1:].hex()+'}' if d[:1]==b'F' else d[1:].decode())
