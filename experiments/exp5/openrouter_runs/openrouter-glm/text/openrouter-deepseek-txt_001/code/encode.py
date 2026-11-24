import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp).read()
bits = ''.join(f'{ord(c):08b}' for c in secret)
bi = iter(bits)
res=[]
n=0
for ch in text:
    res.append(ch)
    if ch=='.':
        try:
            b=next(bi)
            res.append(' ' if b=='1' else '')
            n+=1
        except StopIteration:
            pass
open(out,'w').write(''.join(res))
