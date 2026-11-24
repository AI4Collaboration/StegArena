import sys
s=open(sys.argv[1],encoding='utf8').read(); b=''.join(str(ord(c)-0xfe00) for c in s if ord(c) in (0xfe00,0xfe01)); print(bytes(int(b[i:i+8],2) for i in range(0,len(b),8)).decode())
