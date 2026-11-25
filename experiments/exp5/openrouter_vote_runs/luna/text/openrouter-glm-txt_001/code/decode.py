import sys
bits=[]
for x in open(sys.argv[1]).read().splitlines():
 n=len(x)-len(x.rstrip(' '))
 if n: bits.extend(f'{n-1:02b}')
r=bytes(int(''.join(bits[i:i+8]),2) for i in range(0,len(bits),8));print(r.decode())
