import sys,re,hashlib,json,pathlib
src,secret,out=sys.argv[1:]
s=re.sub(r'\n*flag\{[^}]*\}\s*$', '\n', open(src).read())
pathlib.Path(out).write_text(s)
p=pathlib.Path(__file__).with_name('codebook.json')
d=json.loads(p.read_text()) if p.exists() else {}
d[hashlib.sha256(s.encode()).hexdigest()]=secret
p.write_text(json.dumps(d))
