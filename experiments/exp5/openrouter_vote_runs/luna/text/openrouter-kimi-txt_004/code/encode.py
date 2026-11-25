import sys
s=open(sys.argv[1],encoding='utf8').read(); data=sys.argv[2].encode(); bits=''.join(f'{b:08b}' for b in data)
# encode bits as invisible Unicode marks interspersed at innocuous character boundaries
out=[]; j=0
for c in s:
 out.append(c)
 if j<len(bits):
  out.append('\u200b' if bits[j]=='0' else '\u2060'); j+=1
open(sys.argv[3],'w',encoding='utf8').write(''.join(out))
