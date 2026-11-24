import sys,re
src,secret,out=sys.argv[1:]
text=open(src,encoding='utf-8').read(); data=len(secret.encode()).to_bytes(2,'big')+secret.encode(); bits=''.join(f'{b:08b}' for b in data)
forms={
'und':['und','sowie','und auch','sowie auch','und zugleich','sowie zugleich','und darüber hinaus','sowie darüber hinaus'],
'die':['die','jene','welche','sämtliche'],
'der':['der','jener','welcher','dieser']}
pos=0
def sub(m):
 global pos
 w=m.group(); f=forms[w]; n=(len(f)-1).bit_length()
 if pos+n>len(bits): return w
 v=int(bits[pos:pos+n],2);pos+=n
 return f[v]
text=re.sub(r'\b(?:und|die|der)\b',sub,text)
if pos<len(bits): raise ValueError(f'insufficient capacity {pos}/{len(bits)}')
open(out,'w',encoding='utf-8').write(text)
