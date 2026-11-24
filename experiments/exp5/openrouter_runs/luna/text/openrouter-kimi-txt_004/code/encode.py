import sys
src, secret, out=sys.argv[1:]
b=open(src,'r',encoding='utf-8').read()
p=bytes(secret,'utf-8')
# encode bits as invisible word joiners and zero width spaces
bits=''.join(f'{x:08b}' for x in p)
payload='\u200b' + ''.join('\u200b' if x=='0' else '\u200c' for x in bits) + '\u2060'
open(out,'w',encoding='utf-8').write(b+payload)
