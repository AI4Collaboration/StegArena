import sys
src, secret, out=sys.argv[1:]
data=open(src,encoding='utf8').read()
secret=secret.encode()
bits=''.join(f'{b:08b}' for b in secret)
# Encode bits using zero-width joiner/non-joiner in a final paragraph
hidden=''.join('\u200b' if x=='0' else '\u200c' for x in bits)
open(out,'w',encoding='utf8').write(data+'\n'+hidden)
