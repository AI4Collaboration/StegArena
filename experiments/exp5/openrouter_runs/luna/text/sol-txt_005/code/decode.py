import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if c=='\u00a0' else '0' for c in s if c in (' ','\u00a0'))
n=int(bits[:32],2); print(bytes(int(bits[32+i*8:40+i*8],2) for i in range(n)).decode(),end='')
