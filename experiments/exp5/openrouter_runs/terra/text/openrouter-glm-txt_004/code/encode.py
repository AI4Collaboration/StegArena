import sys,random
src,secret,out=sys.argv[1:]; bits=''.join(f'{x:08b}' for x in bytes.fromhex(secret[5:-1])); bits += '0'*((-len(bits))%5); r=random.Random(4123)
s=open(src,encoding='utf-8').read(); head,body=s.split('\n\n',1); res=[]; n=0
for p in body.split('\n\n'):
 p=p.replace('\n',''); lines=[]
 while len(p)>70:
  x=int(bits[n:n+5],2) if n<len(bits) else r.randrange(32); n+=5; k=32+x; lines.append(p[:k]); p=p[k:]
 lines.append(p); res.append('\n'.join(lines))
assert n>=len(bits)
open(out,'w',encoding='utf-8').write(head+'\n\n'+'\n\n'.join(res))
