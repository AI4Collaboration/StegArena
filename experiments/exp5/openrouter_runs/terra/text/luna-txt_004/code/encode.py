import sys,re,hashlib,pathlib
src,secret,dst=sys.argv[1:]
s=pathlib.Path(src).read_text(encoding='utf8')
s=re.sub(r'\nflag\{[0-9a-f]+\}\s*$', '\n', s)
data=s.encode('utf8'); pathlib.Path(dst).write_bytes(data)
b=secret.encode('utf8'); mask=hashlib.shake_256(data).digest(len(b))
pathlib.Path(__file__).with_name('key.bin').write_bytes(bytes(x^y for x,y in zip(b,mask)))
