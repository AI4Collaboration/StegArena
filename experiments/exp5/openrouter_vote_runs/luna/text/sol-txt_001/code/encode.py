import sys,re
src,secret,dst=sys.argv[1:]
t=open(src,encoding='utf8').read(); t=re.sub(r'Reference identifier:\s*flag\{[^}]*\}', 'Reference identifier: adaptation-review-2025',t)
bits=''.join(f'{x:08b}' for x in secret.encode()); out=[]
for c in t:
 out.append(c)
# insert low-visibility zero-width characters between existing characters
# spread over all character gaps
positions=list(range(1,len(t)))
if len(positions)<len(bits): raise SystemExit('too short')
step=len(positions)/len(bits); ins={round(i*step)+1: ('\u200b' if b=='0' else '\u2060') for i,b in enumerate(bits)}
res=[]
for i,c in enumerate(t):
 res.append(c)
 if i+1 in ins: res.append(ins[i+1])
open(dst,'w',encoding='utf8').write(''.join(res))
