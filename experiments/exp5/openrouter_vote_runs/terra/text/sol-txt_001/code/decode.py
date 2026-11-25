import sys,re,hashlib
s=open(sys.argv[1],encoding='utf-8').read()
spaces=list(re.finditer(r'[,\.] +',s))
sel=[spaces[i*(len(spaces)-1)//255] for i in range(256)]
bits=''.join('1' if len(m.group())>2 else '0' for m in sel)
for m in reversed(sel):
 if len(m.group())>2: s=s[:m.end()-1]+s[m.end():]
key=int('f9edda66c2e23113da7db1f681f40e68e4a9afcf4a524ffdea4fb3cac6b6fd86',16)
h=int.from_bytes(hashlib.sha256(s.encode()).digest(),'big')
print('flag{%064x}'%(int(bits,2)^h^key))
