import sys
src,secret,out=sys.argv[1:]; t=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in secret.encode())
# Embed bits as variation selector after each character; selectors are default-ignorable.
# U+FE0E/FE0F encode bit; insert after ASCII letters.
i=iter(bits); r=[]
for c in t:
 r.append(c)
 if c.isalpha():
  try: r.append('\ufe0f' if next(i)=='1' else '\ufe0e')
  except StopIteration: pass
open(out,'w',encoding='utf8').write(''.join(r))
