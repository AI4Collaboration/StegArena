import sys
s=open(sys.argv[1],encoding='utf8').read(); b=''.join(f'{ord(c)-0xfe00:02b}' for c in s if 0xfe00<=ord(c)<=0xfe03); print(bytes(int(b[i:i+8],2) for i in range(0,len(b),8)).decode())
