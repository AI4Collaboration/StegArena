import sys
s=open(sys.argv[1],encoding='utf8').read(); idx=[i for i,c in enumerate(s) if c.isalpha()]; n=(len('flag{f4a02688ca37d8db1e8beb3510ee7e9b320a357685f79c3883defab25e4cb42d')+1)*8
bits=''.join('1' if s[idx[(j*len(idx))//n]].isupper() else '0' for j in range(n)); r=bytes(int(bits[i:i+8],2) for i in range(0,n,8)); print(r.rstrip(b'\0').decode())
