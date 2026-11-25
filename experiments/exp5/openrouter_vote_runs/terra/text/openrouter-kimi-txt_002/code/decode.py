import sys,unicodedata,random
s=open(sys.argv[1],encoding='utf-8').read(); norm=unicodedata.normalize('NFC',s); pos=[i for i,c in enumerate(norm) if c in 'äöüÄÖÜ']; random.Random(831).shuffle(pos)
forms=[]
for c in s:
 if unicodedata.combining(c): forms[-1]+=c
 else: forms.append(c)
bits=''.join('1' if len(forms[p])>1 else '0' for p in pos[:256]); print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
