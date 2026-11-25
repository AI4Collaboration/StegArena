import sys
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read(); bits=''.join(f'{x:08b}' for x in secret.encode())
# Hide bits as zero-width spaces at selected character boundaries; absence is zero.
step=max(1,len(s)//len(bits)); points=[min(i*step,len(s)-1) for i in range(len(bits))]
a=list(s)
for p,b in reversed(list(zip(points,bits))):
 if b=='1': a.insert(p,'\u200b')
open(out,'w',encoding='utf8').write(''.join(a))
