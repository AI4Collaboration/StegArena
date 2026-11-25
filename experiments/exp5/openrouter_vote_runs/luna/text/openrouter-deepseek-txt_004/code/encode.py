import sys
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf-8').read(); b=secret.encode()
# encode bits using variation selectors attached to invisible spaces? zero width joiner/nonjoiner
bits=''.join(f'{x:08b}' for x in b)
# insert characters in the final line as zero width binary payload
payload=''.join('\u200b' if x=='0' else '\u200c' for x in bits)
open(out,'w',encoding='utf-8').write(s+payload)
