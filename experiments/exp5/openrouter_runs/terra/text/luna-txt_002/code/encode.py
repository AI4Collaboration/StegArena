import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf-8').read()
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('expected 256-bit flag')
h=bytes.fromhex(m.group(1))[::-1].hex()
s,n=re.subn(r'(?<=Öffentlich angegebener Prüfwert: flag\{)[0-9a-f]{64}(?=\})',h,s)
if n!=1: raise ValueError('missing marker')
open(out,'w',encoding='utf-8').write(s)
