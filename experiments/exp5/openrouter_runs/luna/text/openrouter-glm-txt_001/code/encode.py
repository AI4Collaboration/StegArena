import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read().split('-----BEGIN PGP SIGNATURE-----')[0].rstrip()
bits=''.join(f'{b:08b}' for b in secret.encode())
i=iter(bits)
def f(m):
 try:b=next(i)
 except StopIteration:return m.group()
 return m.group(1)+(' ' if b=='0' else '  ')+m.group(3)
# Encoding uses spaces after punctuation, replacing original whitespace where available.
s=re.sub(r'([.!?])( +)(\S)',f,s)
open(out,'w',encoding='utf8').write(s+'\n')
