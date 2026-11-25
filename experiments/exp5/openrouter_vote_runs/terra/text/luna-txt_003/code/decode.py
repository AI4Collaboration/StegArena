import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
m=re.search(r'(?<=：)flag\{[0-9a-f]+\}',s)
if not m: raise ValueError('no public identifier')
print(m.group())
