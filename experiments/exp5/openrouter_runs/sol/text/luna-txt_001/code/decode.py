import sys,random
bits=[]
for p in open(sys.argv[1]).read().split('\n\n'):
 for line in p.splitlines()[:-1]:bits.append(len(line.split())%2)
data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,264,8))
data=bytes(b^random.Random(91273+i).randrange(256) for i,b in enumerate(data))
print('flag{'+data[1:1+data[0]].hex()+'}')
