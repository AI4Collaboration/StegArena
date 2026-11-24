import sys
src,secret,dst=sys.argv[1:]
s=open(src,'r',encoding='utf8').read()
raw=secret.encode(); bits=f'{len(raw):032b}'+''.join(f'{x:08b}' for x in raw)
# Encode bits in visually indistinguishable word separators (ordinary space / nonbreaking space).
pos=[i for i,c in enumerate(s) if c==' ']
if len(pos)<len(bits): raise SystemExit('not enough separators')
a=list(s)
for i,bit in zip(pos,bits):
 if bit=='1': a[i]='\u00a0'
open(dst,'w',encoding='utf8',newline='').write(''.join(a))
