import sys,re
s=open(sys.argv[1],encoding='utf-8').read(); parts=re.split(r'(\s+)',s); ids=[i for i,p in enumerate(parts) if p and p.isspace() and '\n' not in p and '\r' not in p]; n=70*8
sel=[ids[(k+1)*len(ids)//(n+1)] for k in range(n)]; bits=''.join('1' if '\u2009' in parts[i] else '0' for i in sel); print(bytes(int(bits[i:i+8],2) for i in range(0,n,8)).decode(),end='')
