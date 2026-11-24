import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in sys.argv[2].encode())
# Each ordinary ASCII inter-word space carries one bit; doubled spaces encode 1.
slots=[i for i,c in enumerate(s) if c==' ']
if len(slots)<len(bits): raise SystemExit('capacity')
# insert an extra space at selected positions, reverse order
for i in range(len(bits)-1,-1,-1):
 if bits[i]=='1': s=s[:slots[i]+1]+' '+s[slots[i]+1:]
open(sys.argv[3],'w',encoding='utf8').write(s)
