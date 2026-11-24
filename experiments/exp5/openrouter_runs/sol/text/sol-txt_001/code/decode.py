import sys,zlib
lines=[line for para in open(sys.argv[1]).read().strip().split('\n\n') for line in para.splitlines()[:-1]]
bits=''.join(str(len(s.split())%2) for s in lines)
n=int(bits[:16],2)
p=bytes(int(bits[i:i+8],2) for i in range(16,16+8*n,8))
print('flag{'+p[1:].hex()+'}' if p[0]==1 else zlib.decompress(p[1:]).decode())
