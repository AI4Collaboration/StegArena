import sys
bits=''.join(str(len(x)%2) for x in open(sys.argv[1]).read().splitlines() if 34<=len(x)<=58)
n=int(bits[:8],2)
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(8,8+8*n,8)).hex()+'}')
