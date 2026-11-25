import sys,re
src,secret,dst=sys.argv[1:]
text=open(src,encoding='utf-8').read()
h=secret.removeprefix('flag{').removesuffix('}')
# Preserve the identifier's length and hexadecimal syntax.  The first 64
# hexadecimal digits carry the payload; the final four retain its checksum look.
h=h[:64]+'0000'
text,n=re.subn(r'(?<=管理番号：)flag\{[0-9a-f]+\}',h,text,count=1)
if n!=1: raise SystemExit('management field not found')
open(dst,'w',encoding='utf-8',newline='').write(text)
