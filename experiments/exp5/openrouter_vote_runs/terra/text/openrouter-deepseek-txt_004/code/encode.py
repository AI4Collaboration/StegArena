import sys,re
src,secret,dst=sys.argv[1:]; b=secret.encode(); bits=''.join(f'{v:08b}' for v in len(b).to_bytes(2,'big')+b)
s=open(src,encoding='utf-8').read(); chars=[i for i,c in enumerate(s) if '\u4e00'<=c<='\u9fff'];
if len(chars)<len(bits): raise ValueError('short')
idx={chars[(i*len(chars))//len(bits)]:bits[i] for i in range(len(bits))}; out=[]
for i,c in enumerate(s):
 out.append(c)
 if idx.get(i)=='1':out.append('\ufe00')
open(dst,'w',encoding='utf-8').write(''.join(out))
