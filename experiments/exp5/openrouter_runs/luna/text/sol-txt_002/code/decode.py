import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
seps=re.findall(r'(?<=[^\s])([ ]+)(?=[^\s])',s)
bits=''.join('1' if len(x)>1 else '0' for x in seps)
n=int(bits[:16],2); print(bytes(int(bits[i:i+8],2) for i in range(16,16+8*n,8)).decode(),end='')
