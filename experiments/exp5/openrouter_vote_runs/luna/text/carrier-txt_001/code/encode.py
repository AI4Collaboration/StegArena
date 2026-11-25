import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read(); bits=''.join(f'{x:08b}' for x in secret.encode())
it=iter(bits)
def sub(m):
 try: b=next(it)
 except StopIteration:return m.group()
 return m.group()+('\u200b' if b=='1' else '\u2060')
s=re.sub(r'(?<=\S) (?=\S)',sub,s)
open(out,'w',encoding='utf8').write(s)
