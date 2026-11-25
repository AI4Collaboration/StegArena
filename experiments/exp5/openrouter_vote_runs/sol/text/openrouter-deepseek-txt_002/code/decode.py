import sys
bits=''.join(str(len(l.split())%2) for p in open(sys.argv[1]).read().strip().split('\n\n') for l in p.splitlines()[:-1])
n=int(bits[:8],2); b=bytes(int(bits[i:i+8],2) for i in range(8,8+n*8,8));print('flag{'+b.hex()+'}')
