import sys
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in secret.encode()); ix=iter(bits); out_s=[]
for c in s:
 if c==' ':
  try: bit=next(ix)
  except StopIteration: bit='0'
  out_s.append('\t' if bit=='1' else ' ')
 else: out_s.append(c)
try: next(ix); raise SystemExit('insufficient spaces')
except StopIteration: pass
open(out,'w',encoding='utf8').write(''.join(out_s))
