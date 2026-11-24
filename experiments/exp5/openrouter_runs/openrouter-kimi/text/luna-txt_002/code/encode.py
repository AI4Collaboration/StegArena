import sys,re
src,secret,out=sys.argv[1:]
text=open(src,encoding='utf-8').read()
text=re.sub(r'\n*Öffentlich angegebener Prüfwert:.*?\s*$', '\n', text, flags=re.S)
data=len(secret.encode()).to_bytes(2,'big')+secret.encode()
bits=''.join(f'{b:08b}' for b in data)
pos=[m.end() for m in re.finditer(r'\S',text)]
if len(pos)<len(bits): raise SystemExit('not enough characters')
a=list(text)
for p,b in zip(reversed(pos[:len(bits)]),reversed(bits)):
 a.insert(p,'\u200b' if b=='0' else '\u200c')
open(out,'w',encoding='utf-8').write(''.join(a))
