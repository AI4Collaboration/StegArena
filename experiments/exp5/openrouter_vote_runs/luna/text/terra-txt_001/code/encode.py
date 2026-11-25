import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in secret.encode())
bits+= '0' * ((2-len(bits)%2)%2)
# encode pairs in whitespace after words: 1,2,3,4 ASCII spaces
vals=[int(bits[i:i+2],2)+1 for i in range(0,len(bits),2)]
idx=iter(vals)
def sub(m):
 try: return ' '*next(idx)
 except StopIteration: return m.group()
# Replace a sufficient number of single spaces only
s=re.sub(r'(?<=\S) (?=\S)',sub,s,count=len(vals))
open(out,'w',encoding='utf8').write(s)
