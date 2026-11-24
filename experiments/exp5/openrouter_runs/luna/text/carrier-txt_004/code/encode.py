import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in sys.argv[2].encode()); out=[]; j=0
for ch in s:
 out.append(ch)
 if ch=='、' and j<len(bits):
  pair=bits[j:j+2].ljust(2,'0'); out.append(chr(0xfe00+int(pair,2))); j+=2
if j<len(bits): raise SystemExit('insufficient anchors')
open(sys.argv[3],'w',encoding='utf8').write(''.join(out))
