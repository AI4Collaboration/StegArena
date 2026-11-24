import sys
src, secret, dst = sys.argv[1:]
text = open(src, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data)
pairs = {'а':'a', 'е':'e', 'о':'o', 'с':'c', 'р':'p', 'х':'x'}
pos = 0
out = []
for ch in text:
    if ch in pairs and pos < len(bits):
        out.append(pairs[ch] if bits[pos] == '1' else ch)
        pos += 1
    else:
        out.append(ch)
if pos != len(bits):
    raise SystemExit('Not enough carrier characters')
open(dst, 'w', encoding='utf-8', newline='').write(''.join(out))
