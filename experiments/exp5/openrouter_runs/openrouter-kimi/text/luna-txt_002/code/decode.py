import sys
s=open(sys.argv[1],encoding='utf-8').read()
bits=''.join('0' if c=='\u200b' else '1' for c in s if c in '\u200b\u200c')
n=int(bits[:16],2)
print(bytes(int(bits[i:i+8],2) for i in range(16,16+8*n,8)).decode())
