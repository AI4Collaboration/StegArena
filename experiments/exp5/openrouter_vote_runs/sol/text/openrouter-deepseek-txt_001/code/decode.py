import sys
vals=[]
for p in open(sys.argv[1]).read().strip().split('\n\n'):
    lines=p.splitlines()
    if len(lines)<2 or p.startswith('To:'):continue
    vals.extend(len(x.split())%4 for x in lines[:-1])
b=bytes(sum(vals[i+j]<<(6-2*j) for j in range(4)) for i in range(0,len(vals)-3,4))
n=int.from_bytes(b[:2],'big')
print('flag{'+b[2:2+n].hex()+'}')
