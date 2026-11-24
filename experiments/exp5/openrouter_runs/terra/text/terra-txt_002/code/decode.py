import sys,unicodedata
s=open(sys.argv[1],encoding='utf-8').read(); bits='';i=0
while i<len(s) and len(bits)<256:
 c=s[i]
 if c in 'äöüÄÖÜ': bits+='0'
 elif c in 'aouAOU' and i+1<len(s) and s[i+1]=='\u0308': bits+='1';i+=1
 i+=1
assert len(bits)==256
print('flag{'+bytes(int(bits[j:j+8],2) for j in range(0,256,8)).hex()+'}')
