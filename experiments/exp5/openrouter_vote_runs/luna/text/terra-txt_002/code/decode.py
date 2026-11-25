import sys,re
s=open(sys.argv[1],encoding='utf8').read()
bits=''.join('1' if len(x)>1 else '0' for x in re.findall(r' +',s))
out=bytearray()
for i in range(0,len(bits)-7,8):
 out.append(int(bits[i:i+8],2))
 if out.endswith(b'}'):
  break
print(out.decode())
