import sys
src,secret,out=sys.argv[1:]
t=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in (secret+'\0').encode())
# Encode with subtle alternating hyphen glyphs in naturally occurring hyphenated words? substitute space vs NBSP
# NBSP is semantically equivalent and visually indistinguishable.
chars=list(t); inds=[i for i,c in enumerate(chars[:-1]) if c==' ' and chars[i+1] not in '\n\r ']
if len(inds)<len(bits): raise Exception('capacity')
for i,b in reversed(list(zip(inds,bits))):
 if b=='1': chars[i]='\u00a0'
open(out,'w',encoding='utf8').write(''.join(chars))
