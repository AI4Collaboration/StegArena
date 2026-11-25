import sys
src,secret,dst=sys.argv[1:]
t=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))
pairs=[('布置','安排')]
pos=[]
for a,b in pairs:
 i=0
 while (j:=t.find(a,i))>=0: pos.append((j,a,b));i=j+len(a)
pos.sort(key=lambda x:(x[0],-len(x[1])))
sel=[];end=-1
for x in pos:
 if x[0]>=end:sel.append(x);end=x[0]+len(x[1])
assert len(sel)>=len(bits)
for (i,a,b),v in reversed(list(zip(sel,bits))):
 if v=='1':t=t[:i]+b+t[i+len(a):]
open(dst,'w',encoding='utf8').write(t)
