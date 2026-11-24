import sys, textwrap, random
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data)
paras = text.split('\n\n')
lines = []
for pi, para in enumerate(paras):
    lines.extend(textwrap.wrap(para, width=44) or [''])
    if pi < len(paras)-1: lines.append('')
assert len(lines) >= len(bits), (len(lines), len(bits))
random.seed(1234)
out_lines=[]
for i,l in enumerate(lines):
    if i < len(bits) and bits[i]=='1':
        # insert a space after a random word (not last)
        w = l.split(' ')
        if len(w) > 1:
            j = random.randrange(1, len(w))
            w.insert(j, '')
            l = ' '.join(w)
    out_lines.append(l+'\n')
open(out,'w',encoding='utf-8',newline='').write(''.join(out_lines))
