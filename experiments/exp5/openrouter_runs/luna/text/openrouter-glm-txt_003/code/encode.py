import sys,base64
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read()
b=base64.urlsafe_b64encode(secret.encode()).decode().rstrip('=')
bits=''.join(f'{ord(c):08b}' for c in b)
# Embed bits as variation selectors after existing ideographic commas? VS characters are invisible
# pair zero-width joiner/non-joiner chars distributed across paragraph boundaries
chars='\u200b\u200c'
# binary payload, use variation selectors in sequences after ideographic punctuation
payload=''.join(chars[int(x)] for x in bits)
# Put discreetly at end; decoder removes all zero-width markers
open(out,'w',encoding='utf8').write(s.rstrip()+payload+'\n')
