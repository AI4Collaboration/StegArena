import sys
src,secret,dst=sys.argv[1:]
text=open(src,encoding='utf-8').read()
payload=len(secret.encode()).to_bytes(2,'big')+secret.encode()
bits=''.join(f'{b:08b}' for b in payload)
positions=[i for i,c in enumerate(text) if c in ',.;:-\'’"“”()!?/']
if len(positions)<len(bits): raise SystemExit('Insufficient punctuation')
chosen={positions[(i*len(positions))//len(bits)]:bit for i,bit in enumerate(bits)}
alt={',':'،','.':'․',';':'؛',':':'∶','-':'‐',"'":'ʼ','’':'ʼ','"':'″','“':'″','”':'″','(':'❨',')':'❩','!':'❗','?':'❔','/':'⁄'}
out=''.join(alt[c] if i in chosen and chosen[i]=='1' else c for i,c in enumerate(text))
open(dst,'w',encoding='utf-8',newline='\n').write(out)
