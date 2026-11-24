import sys,re
src,secret,out=sys.argv[1:]; s=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in secret.encode())
parts=re.split(r'(\s+)',s); slots=[i for i in range(1,len(parts),2) if parts[i]==' ']
if len(slots)<len(bits): raise SystemExit('insufficient capacity')
for i,b in zip(slots,bits):
 if b=='1': parts[i]='\u00a0'
open(out,'w',encoding='utf8').write(''.join(parts))
