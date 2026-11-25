import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in secret.encode())
# Encode bitstream using one/two spaces at ordinary word boundaries.
idx=iter(bits)
def sub(m):
 try: bit=next(idx)
 except StopIteration: return m.group(0)
 return m.group(1)+('  ' if bit=='1' else ' ')+m.group(2)
s=re.sub(r'([^\S\n]*)(\S)(\s+)(?=\S)',lambda m:m.group(0),s) if False else s
# apply spaces between words while retaining all original text otherwise
pat=re.compile(r'([^\s]+)([ \t]+)(?=[^\s])')
def repl(m):
 try: bit=next(idx)
 except StopIteration:return m.group(0)
 return m.group(1)+('  ' if bit=='1' else ' ')+m.group(0)[len(m.group(1))+len(m.group(2)):]
s=pat.sub(repl,s)
open(out,'w',encoding='utf8').write(s)
