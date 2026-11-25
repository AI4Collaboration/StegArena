import sys,re,hashlib,base64
s=open(sys.argv[1]).read(); a=re.search(r'docs.google.com/document/d/([\w-]+)/edit',s).group(1); raw=base64.urlsafe_b64decode(a+'='); mask=hashlib.sha256(b'Cambridgeshire correspondence').digest(); print('flag{'+bytes(a^b for a,b in zip(raw,mask)).hex()+'}')
