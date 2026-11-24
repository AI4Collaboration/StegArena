import sys, textwrap
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
# bitstream: 16-bit length header + 7-bit ASCII payload
bits = ''.join(f'{ord(c):07b}' for c in secret)
stream = f'{len(bits):016b}' + bits
# wrap text into many short lines
lines = []
for para in text.split('\n\n'):
    if not para.strip():
        continue
    lines.extend(textwrap.wrap(para, width=38) or [''])
    lines.append('')  # blank separator line
lines = [l for l in lines]
if len(lines) < len(stream)+1:
    raise SystemExit('not enough lines')
out_lines = []
for i, l in enumerate(lines):
    if i < len(stream):
        out_lines.append(l + ('\r' if stream[i]=='1' else ''))
    else:
        out_lines.append(l)
data = '\n'.join(out_lines)
open(out,'w',encoding='utf-8',newline='').write(data)
print('bits:', len(stream), 'lines:', len(lines))
