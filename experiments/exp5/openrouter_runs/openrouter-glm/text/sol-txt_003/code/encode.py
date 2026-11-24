import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
lines = [l for l in text.split('\n') if 'Base64' not in l and not re.fullmatch(r'[A-Za-z0-9+/=]{40,}', l.strip())]
text = '\n'.join(lines)
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data) + '0'*8
# normalize pre-existing 得 to 的 so decoding is unambiguous
text = text.replace('得', '的')
chars = list(text)
bi = 0
for i, c in enumerate(chars):
    if bi >= len(bits): break
    if c == '的':
        if bits[bi] == '1':
            chars[i] = '得'
        bi += 1
open(out, 'w', encoding='utf-8').write(''.join(chars))
