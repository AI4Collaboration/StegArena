import sys,re
src,secret,dst=sys.argv[1:]; assert re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret)
vals=[(x>>i)&1 for x in bytes.fromhex(secret[5:-1]) for i in range(7,-1,-1)]
s=open(src,encoding='utf-8').read();p=s.split('\n\n'); idx=0
for j in range(2,len(p)-1):
 rem=p[j];lines=[]
 while len(rem)>88:
  spaces=[m.start() for m in re.finditer(' ',rem) if 10<=m.start()<=160]
  if idx<len(vals):
   choices=[x for x in spaces if x%2==vals[idx]];assert choices
   point=min(choices,key=lambda x:abs(x-72));idx+=1
  else:point=min(spaces,key=lambda x:abs(x-72))
  lines.append(rem[:point]);rem=rem[point+1:]
 lines.append(rem);p[j]='\n'.join(lines)
assert idx==256
open(dst,'w',encoding='utf-8').write('\n\n'.join(p))
