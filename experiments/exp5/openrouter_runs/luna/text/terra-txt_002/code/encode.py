import sys,re
src,secret,out=sys.argv[1:]; s=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in secret.encode()); letters=list(re.finditer(r'[A-Za-z]',s)); start=len(letters)-len(bits)
if start<0:raise SystemExit('no capacity')
chars=list(s)
for i,b in enumerate(bits):
 p=letters[start+i].start(); c=chars[p]; chars[p]=c.upper() if b=='1' else c.lower()
open(out,'w',encoding='utf8').write(''.join(chars))
