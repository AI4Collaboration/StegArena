import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
bits = ''.join(format(b,'08b') for b in secret.encode('utf-8')) + '0'*8
lines = text.split('\n')
# distribute bits as trailing whitespace: space=0, tab=1, appended to lines round-robin
i = 0
def chunk_for(line):
    global i
    n = 0
    s = ''
    while i < len(bits) and n < 40:
        s += '\t' if bits[i]=='1' else ' '
        i += 1; n += 1
    return s
new = []
for line in lines:
    if i < len(bits) and line.strip():
        line = line + ' ' + chunk_for(line)
    new.append(line)
assert i >= len(bits), 'not enough capacity'
open(out,'w',encoding='utf-8').write('\n'.join(new))
