import sys
p,key,out=sys.argv[1:]; s=open(p,encoding='utf8').read(); s=''.join(c for c in s if not 0xfe00<=ord(c)<=0xfe0f)
b=''.join(f'{x:08b}' for x in key.encode()); chunks=[s[i:i+1] for i in range(len(s))]
assert len(chunks)>=len(b)
# use innocuous variation selectors split throughout text
for i,bit in enumerate(b): chunks[i]+=chr(0xfe00+int(bit))
open(out,'w',encoding='utf8').write(''.join(chunks))
