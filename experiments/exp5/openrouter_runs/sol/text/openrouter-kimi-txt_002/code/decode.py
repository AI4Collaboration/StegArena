import sys
bits=''.join(str(len(line.split())%2) for p in open(sys.argv[1]).read().strip().split('\n\n') for line in p.splitlines()[:-1])
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
