import sys
src,secret,out=sys.argv[1:]
t=open(src,encoding='utf8').read(); b=''.join(f'{x:08b}' for x in secret.encode())
# visually confusable Latin/Cyrillic substitutions
pairs={'а':'a','е':'e','о':'o','р':'p','с':'c','х':'x','у':'y','к':'k','м':'m','т':'t','в':'b'}
i=0; res=[]
for c in t:
 if c in pairs and i<len(b):
  res.append(pairs[c] if b[i]=='1' else c); i+=1
 else: res.append(c)
if i<len(b): raise SystemExit('insufficient carrier')
open(out,'w',encoding='utf8').write(''.join(res))
