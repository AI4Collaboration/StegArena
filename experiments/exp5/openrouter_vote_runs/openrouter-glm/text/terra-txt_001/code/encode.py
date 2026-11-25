import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp).read()
m = re.fullmatch(r'flag\{([0-9a-f]+)\}', secret)
hexs = m.group(1) if m else secret.encode().hex()
bits = ''.join(format(int(c,16),'04b') for c in hexs)
pat = re.compile(r'[^.!?]*[.!?]+|[^.!?]+$')
ms = list(pat.finditer(text))
assert len(ms) >= len(bits)//2
res=[]; prev=0; i=0
for mt in ms:
    s = mt.group(0)
    if i < len(bits)//2:
        tgt = int(bits[2*i:2*i+2],2)
        cur = len(s.split()) % 4
        k = (tgt - cur) % 4
        if k:
            words = s.split(' ')
            j = 1 if len(words)>1 else 0
            words = words[:j] + ['and']*k + words[j:]
            s = ' '.join(words)
        i += 1
    res.append(text[prev:mt.start()]); res.append(s); prev = mt.end()
res.append(text[prev:])
t2 = ''.join(res)
need = len(bits) - 2*i
lines = t2.split('\n')
assert len(lines) >= need
out_lines=[]
for idx,ln in enumerate(lines):
    if idx < need:
        b = bits[2*i+2*idx:2*i+2*idx+2]
        if b:
            ln = ln + ' and'*int(b,2)
    out_lines.append(ln)
open(out,'w').write('\n'.join(out_lines))
