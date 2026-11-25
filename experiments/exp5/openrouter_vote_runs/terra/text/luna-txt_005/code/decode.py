import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
print('flag{'+re.search(r'(?<=Reference SHA-256: )[0-9a-f]{64}',s).group()+'}')
