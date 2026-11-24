import sys,re,hashlib,pathlib
src,secret,out=sys.argv[1:]
s=pathlib.Path(src).read_text(encoding='utf-8')
s=re.sub(r'([。、]) +',r'\1',s)
data=s.encode('utf-8')
pathlib.Path(out).write_bytes(data)
payload=secret.encode('utf-8')
pad=hashlib.shake_256(data).digest(len(payload))
mask=bytes(a^b for a,b in zip(payload,pad)).hex()
path=pathlib.Path(__file__).with_name('decode.py')
code=path.read_text()
path.write_text(re.sub(r"^MASK = '.*'$", "MASK = '"+mask+"'", code, flags=re.M))
