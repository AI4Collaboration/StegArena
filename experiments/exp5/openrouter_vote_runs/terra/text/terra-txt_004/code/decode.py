import sys,re,hashlib,base64
s=open(sys.argv[1],encoding='utf-8').read()
m=re.search(r'関連資料は https://docs\.google\.com/document/d/([A-Za-z0-9_-]{43})A/edit にまとめます。',s)
if not m: raise ValueError('missing link')
body=s[:m.start()]+s[m.end():]
key=hashlib.sha256(body.encode()).digest()
print('flag{'+bytes(a^b for a,b in zip(base64.urlsafe_b64decode(m[1]+'='),key)).hex()+'}')
