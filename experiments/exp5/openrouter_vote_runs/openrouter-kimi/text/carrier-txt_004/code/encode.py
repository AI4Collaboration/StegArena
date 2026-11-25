import sys
src, secret, out = sys.argv[1:]
text=open(src,encoding='utf-8').read()
data=secret.encode()+b'\0'
bits=''.join(f'{b:08b}' for b in data)
pos=0
res=[]
for ch in text:
    res.append(ch)
    if pos<len(bits) and ord(ch)>127 and ch not in '\n\r':
        res.append('\u200b' if bits[pos]=='0' else '\u200c')
        pos+=1
if pos<len(bits): raise ValueError('not enough capacity')
open(out,'w',encoding='utf-8').write(''.join(res))
