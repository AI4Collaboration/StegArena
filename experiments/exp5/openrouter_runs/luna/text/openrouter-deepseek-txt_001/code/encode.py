import sys
s=open(sys.argv[1],encoding='utf-8').read(); secret=sys.argv[2]
bits=''.join(f'{x:08b}' for x in secret.encode())+'1111111111111110'
# Invisible word-joiner carries bits at word boundaries.
pos=[i for i,c in enumerate(s) if c==' ']
if len(pos)<len(bits): raise SystemExit('capacity')
a=list(s)
for i,b in zip(pos,bits):
 if b=='1': a[i]='\u2060 '
open(sys.argv[3],'w',encoding='utf-8').write(''.join(a))
