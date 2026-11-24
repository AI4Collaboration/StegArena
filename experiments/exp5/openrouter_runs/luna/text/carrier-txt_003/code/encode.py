import sys
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read(); token=secret[5:-1]; bits=''.join(f'{int(token[i:i+2],16):08b}' for i in range(0,len(token),2))
# Store the code in variation selectors, invisibly attached to punctuation.
# selector U+FE00/U+FE01 are sequence marks; decoder strips them from visible prose.
a=list(s); idx=[i for i,c in enumerate(a) if c in '，。' ]
if len(idx)<len(bits): raise SystemExit('insufficient capacity')
for i,b in zip(idx,bits): a[i]+= '\ufe00' if b=='0' else '\ufe01'
open(out,'w',encoding='utf8').write(''.join(a))
