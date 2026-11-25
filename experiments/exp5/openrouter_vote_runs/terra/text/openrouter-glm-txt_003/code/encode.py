import sys,re,zlib
s=open(sys.argv[1],encoding='utf8').read(); secret=sys.argv[2].encode();m=re.fullmatch(rb'flag\{([0-9a-f]{64})\}',secret)
if m:p=b'\x01'+bytes.fromhex(m.group(1).decode())
else:
 c=zlib.compress(secret)
 if len(c)>31:raise ValueError('too long')
 p=bytes([len(c)+2])+c+b'\0'*(32-len(c))
r=int.from_bytes(p,'big'); out=[];k=0
for i,c in enumerate(s):
 out.append(c)
 if c in '，。、' and i+1<len(s) and s[i+1]!='\n' and k<264:
  if (r>>k)&1:out.append('\n')
  k+=1
if k<264:raise ValueError(k)
open(sys.argv[3],'w',encoding='utf8').write(''.join(out))
