import sys
s=open(sys.argv[1],encoding='utf8').read().splitlines()
b=''.join('1' if x.endswith(' ') else '0' for x in s)
print(bytes(int(b[i:i+8],2) for i in range(0,len(b)-7,8)).decode())
