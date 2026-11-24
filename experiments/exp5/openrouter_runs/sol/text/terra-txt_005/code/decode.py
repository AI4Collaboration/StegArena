import sys,hashlib
s=open(sys.argv[1]).read();bits=''.join(str(len(line)%2) for para in s.strip().split('\n\n') for line in para.splitlines()[:-1] if 40<=len(line)<=80)
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8));b=bytes(v^hashlib.sha256(str(i).encode()).digest()[0] for i,v in enumerate(b));n=int.from_bytes(b[:2],'big');p=b[2:2+n]
print('flag{'+p[1:].hex()+'}' if p[0]==1 else p[1:].decode())
