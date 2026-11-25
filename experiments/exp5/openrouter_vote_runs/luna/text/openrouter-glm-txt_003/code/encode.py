import sys
s=open(sys.argv[1],encoding='utf8').read(); key=sys.argv[2].encode(); bits=''.join(f'{x:08b}' for x in key)
# Represent binary in innocuous typographic spacing after each Chinese character: regular vs ideographic space.
pos=[i for i,c in enumerate(s) if '\u4e00'<=c<='\u9fff']
# insert a space after each selected character; space choice encodes bit
m=dict(zip(pos,bits)); out=[]
for i,c in enumerate(s):
 out.append(c)
 if i in m: out.append('\u3000' if m[i]=='1' else ' ')
open(sys.argv[3],'w',encoding='utf8').write(''.join(out))
