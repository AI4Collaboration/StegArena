import sys
s=open(sys.argv[1],encoding='utf8').read()
h=''.join(c for c in s if c in '\u200b\u200c')
b=''.join('0' if c=='\u200b' else '1' for c in h)
print(bytes(int(b[i:i+8],2) for i in range(0,len(b),8)).decode())
