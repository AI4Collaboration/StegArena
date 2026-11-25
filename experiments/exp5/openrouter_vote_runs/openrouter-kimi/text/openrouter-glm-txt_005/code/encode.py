import sys, re
src, secret, dst = sys.argv[1:]
data = secret.encode()
bits = ''.join(f'{b:08b}' for b in data[:64])
print(len(list(values)), file=sys.stderr)


print(len(bits), file=sys.stderr)
print(len(re.findall(r'([.!?])([ \n\u00a0\u2009\u2002])', open(src).read())), file=sys.stderr)


print(len(bits)//2, file=sys.stderr)
print(len(data), len(bits), file=sys.stderr)
spaces = [' ', '\u00a0', '\u2009', '\u2002']
values = iter(int(bits[i:i+2], 2) for i in range(0, len(bits), 2))
text = open(src, encoding='utf-8').read()
# One bit per sentence: ordinary space (0) or non-breaking space (1).
pos = 0
out = []
for value in values:
    m = re.search(r'([.!?])([ \n\u00a0\u2009\u2002])', text[pos:])
    if not m:
        raise ValueError('not enough sentences')
    a, b = pos + m.start(2), pos + m.end(2)
    out.append(text[pos:a])
    out.append(spaces[value])
    pos = b
out.append(text[pos:])
open(dst, 'w', encoding='utf-8', newline='').write(''.join(out))
