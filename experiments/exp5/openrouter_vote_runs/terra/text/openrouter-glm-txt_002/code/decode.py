import sys
s=open(sys.argv[1],encoding='utf-8').read();vals=[]
for p in s.split('\n\n')[2:-1]: vals.extend(len(line)%2 for line in p.split('\n')[:-1])
vals=vals[:256];assert len(vals)==256
b=bytes(sum(vals[i+j]<<(7-j) for j in range(8)) for i in range(0,256,8))
print('flag{'+b.hex()+'}')
