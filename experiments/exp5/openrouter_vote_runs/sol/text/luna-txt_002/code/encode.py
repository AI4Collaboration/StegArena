import sys,re,hashlib
src,secret,out=sys.argv[1:]
text=open(src).read()
h=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret).group(1)
mask=hashlib.sha256(b'public archival checksum v1').digest()
encoded=bytes(a^b for a,b in zip(bytes.fromhex(h),mask)).hex()
text=re.sub(r'flag\{[0-9a-f]+\}', 'flag{'+encoded+'}',text)
open(out,'w').write(text)
