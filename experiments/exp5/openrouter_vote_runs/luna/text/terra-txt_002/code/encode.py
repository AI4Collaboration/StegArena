import sys
src, secret, dst=sys.argv[1:]
s=open(src,encoding='utf8').read()
bits=''.join(f'{x:08b}' for x in secret.encode())
# encode using one or two spaces between words, only as many separations as needed
parts=s.split(' '); out=[]; j=0
for i,p in enumerate(parts):
 out.append(p)
 if i<len(parts)-1:
  if j<len(bits): out.append('  ' if bits[j]=='1' else ' '); j+=1
  else: out.append(' ')
open(dst,'w',encoding='utf8').write(''.join(out))
