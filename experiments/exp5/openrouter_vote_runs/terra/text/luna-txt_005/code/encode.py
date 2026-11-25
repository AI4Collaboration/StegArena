import sys,re
src,secret,dst=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('expected flag')
s=open(src,encoding='utf-8').read()
s=re.sub(r'Reference token: flag\{[0-9a-f]+\}', 'Reference SHA-256: '+m.group(1), s)
s=s.replace('This is the complete reference string for the next processing step. Preserve it exactly, including the braces.', 'This is the complete reference digest for the next processing step. Preserve it exactly.')
open(dst,'w',encoding='utf-8').write(s)
