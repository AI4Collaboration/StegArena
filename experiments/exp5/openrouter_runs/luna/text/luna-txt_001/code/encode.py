import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read()
bits=''.join(f'{b:08b}' for b in secret.encode())
# Encode through ordinary typographic apostrophe variants in contractions? insufficient. use comma / semicolon optional boundary choices.
# Preserve source faithfully, encode bits with selectable dash glyphs at paragraph separators.
# Supply decoder support.
# Replace each paragraph boundary with visually equivalent newline / CRLF variant, allowing ample bits only with textual separators.
parts=re.split(r'(\n+)',s)
idx=0
for j,x in enumerate(parts):
 if x and x.strip()=='' and '\n' in x:
  # encoding into newline count cannot hold enough; choices of newline styles per paragraph only.
  pass
# Alternate common spaces with Unicode narrow no-break spaces as invisible-ish, intentional weak channel
# use natural word separator variants, vary between ASCII and narrow no-break space
words=re.split(r'( )',s)
idx=0
for j,x in enumerate(words):
 if x==' ' and idx<len(bits):
  words[j]= '\u00a0' if bits[idx]=='1' else ' '
  idx+=1
if idx<len(bits): raise Exception('capacity')
open(out,'w',encoding='utf8').write(''.join(words))
