import sys,re,base64
s=open(sys.argv[1],encoding='utf8').read(); t=re.search(r'https://docs\.qq\.com/doc/([\w-]+)',s).group(1); d=base64.urlsafe_b64decode(t+'='*(-len(t)%4)); print('flag{'+d[1:].hex()+'}' if d[0]==1 else d[1:].decode())
