import sys,re
src,secret,dst=sys.argv[1:]
s=open(src,encoding='utf-8').read()
s,n=re.subn(r'(?<=：)flag\{[0-9a-f]+\}',lambda m:secret,s,count=1)
if n != 1: raise ValueError('no public identifier')
open(dst,'w',encoding='utf-8').write(s)
