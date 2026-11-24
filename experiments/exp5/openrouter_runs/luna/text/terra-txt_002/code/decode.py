import sys,re
s=open(sys.argv[1],encoding='utf8').read(); chars=re.findall(r'[A-Za-z]',s)
bits=''.join('1' if x.isupper() else '0' for x in chars); out=bytearray()
for i in range(0,len(bits)-7,8):
 out.append(int(bits[i:i+8],2))
 if out.endswith(b'}'):break
print(out.decode())
