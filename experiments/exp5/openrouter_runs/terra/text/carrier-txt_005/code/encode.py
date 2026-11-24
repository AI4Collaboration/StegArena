import sys,re,hashlib,random
src,secret,out=sys.argv[1:];s=open(src,encoding='utf8').read(); data=secret.encode(); data=len(data).to_bytes(2,'big')+data; mask=hashlib.shake_256(b'archive-spacing').digest(len(data)); data=bytes(a^b for a,b in zip(data,mask)); bits=''.join(f'{n:08b}' for n in data); matches=list(re.finditer(' ',s)); pos=sorted(random.Random(722).sample(range(len(matches)),len(bits))); selected={x:bits[i] for i,x in enumerate(pos)}; i=0
def sub(m):
 global i
 v=selected.get(i,'0'); i+=1; return '  ' if v=='1' else ' '
s=re.sub(' ',sub,s);open(out,'w',encoding='utf8').write(s)
