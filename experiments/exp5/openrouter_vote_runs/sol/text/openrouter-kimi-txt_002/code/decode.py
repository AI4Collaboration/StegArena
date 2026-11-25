import sys
bits=''
for p in open(sys.argv[1]).read().strip().split('\n\n')[1:-1]:
 for l in p.splitlines()[:-1]:bits+=str(len(l)%2)
bits=bits[:256]
print('flag{'+''.join(f'{int(bits[i:i+4],2):x}' for i in range(0,256,4))+'}')
