import sys,re
src,secret,out=sys.argv[1:]
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): raise ValueError('expected flag with 64 hexadecimal digits')
bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))
s=open(src,encoding='utf-8').read(); s='\n'.join(x.rstrip(' \t') for x in s.split('\n'))
parts=s.split('、')
if len(parts)<=len(bits): raise ValueError('insufficient commas')
t=parts[0]
for i,p in enumerate(parts[1:]): t+=('、' if i>=len(bits) or bits[i]=='1' else '')+p
open(out,'w',encoding='utf-8').write(t)
