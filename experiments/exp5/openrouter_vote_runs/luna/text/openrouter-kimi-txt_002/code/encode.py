import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read();s=re.sub(r'flag\{[^}]*\}','',s,flags=re.I)
bits=''.join(f'{b:08b}' for b in secret.encode())+'00000000'
lines=s.splitlines(keepends=True)
# marker line starts with non-whitespace for decoder then bits
lines.append('PAYLOAD\n')
for bit in bits: lines.append((' ' if bit=='1' else '')+'\n')
open(out,'w',encoding='utf8').write(''.join(lines))
