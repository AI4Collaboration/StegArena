import sys
src,secret,dst=sys.argv[1:]
data=open(src,encoding='utf-8').read()
bits=''.join(f'{b:08b}' for b in secret.encode())
# Encode with visually confusable Cyrillic/Latin lowercase a, e, o; keep the text readable.
choices={'а':('а','a'),'е':('е','e'),'о':('о','o')}
positions=[(i,c) for i,c in enumerate(data) if c in choices]
if len(positions)<len(bits): raise SystemExit('insufficient characters')
out=list(data)
for (i,c),bit in zip(positions,bits): out[i]=choices[c][int(bit)]
open(dst,'w',encoding='utf-8').write(''.join(out))
