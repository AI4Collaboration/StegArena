import sys,re
src,secret,out=sys.argv[1:]
text=open(src,encoding='utf-8').read()
text=re.sub(r'\n?-----BEGIN PGP SIGNATURE-----.*?-----END PGP SIGNATURE-----\n?','',text,flags=re.S)
bits=''.join(f'{b:08b}' for b in secret.encode())
pos=[m.start() for m in re.finditer(' ',text)]
assert len(pos)>=len(bits)
chars=list(text)
for p,b in zip(pos,bits):
    if b=='1': chars[p]='\u200b'
open(out,'w',encoding='utf-8').write(''.join(chars))
