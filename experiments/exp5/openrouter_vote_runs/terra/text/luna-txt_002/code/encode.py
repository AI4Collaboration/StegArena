import sys,re
src,secret,out=sys.argv[1:]
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): raise ValueError('unsupported secret')
s=open(src,encoding='utf-8').read()
s,n=re.subn(r'Öffentlich angegebener Prüfwert: flag\{[^}]+\}',lambda m:'Öffentlich angegebener Prüfwert: '+secret[5:-1],s)
if n!=1: raise ValueError('missing check')
open(out,'w',encoding='utf-8').write(s)
