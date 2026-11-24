import sys
s=open(sys.argv[1],encoding='utf8').read()
bits=''.join('1' if c=='\u00a0' else '0' for c in s if c in (' ','\u00a0'))[:560]
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
