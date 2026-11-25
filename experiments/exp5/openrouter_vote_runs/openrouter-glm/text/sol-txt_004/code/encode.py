import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inp, encoding='utf-8').read()
if not data.endswith('\n'):
    data += '\n'
data += ' ' * 16  # extra whitespace capacity
bits = ''.join(f'{ord(c):08b}' for c in secret) + '0'*8
bi = 0
def enc_ws(ws):
    global bi
    r = ''
    for c in ws:
        if bi < len(bits):
            b = bits[bi]; bi += 1
            r += '\t' if b=='1' else ' '
        else:
            r += c
    return r
out_lines = []
for l in data.split('\n'):
    core = l.rstrip(' \t')
    if core == '':
        out_lines.append(l)
        continue
    # encode inter-word whitespace inside core
    parts = re.split(r'([ \t]+)', core)
    newparts = [enc_ws(p) if i % 2 == 1 else p for i, p in enumerate(parts)]
    newcore = ''.join(newparts)
    # encode trailing whitespace
    trail = l[len(core):]
    out_lines.append(newcore + enc_ws(trail))
if bi < len(bits):
    raise SystemExit('not enough whitespace')
open(out,'w',encoding='utf-8').write('\n'.join(out_lines))
