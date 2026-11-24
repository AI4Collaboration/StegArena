import sys
s=open(sys.argv[1]).read();bits=''
for p in s.split('\n\n'):
    lines=p.splitlines()
    if len(lines)<6:continue
    bits+=''.join(str(len(x)%2) for x in lines[:-1])
n=int(bits[:8],2)
b=bytes(int(bits[i:i+8],2) for i in range(8,8+8*n,8))
print('flag{'+b.hex()+'}')
