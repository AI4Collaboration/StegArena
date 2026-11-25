import sys,re
src,secret,out=sys.argv[1:]; text=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in secret.encode())+'1111111111111110'
# Invisible variation selectors appended at word boundaries: text presentation selector denotes 0, emoji selector denotes 1.
slots=list(re.finditer(r'(?<=\w) ',text,flags=re.UNICODE))
if len(slots)<len(bits): raise SystemExit('carrier shortage')
res=[]; last=0
for m,bit in zip(slots,bits):
 res.append(text[last:m.start()]); res.append(('\ufe0e' if bit=='0' else '\ufe0f')); res.append(text[m.start():m.end()]); last=m.end()
res.append(text[last:]); open(out,'w',encoding='utf8').write(''.join(res))
