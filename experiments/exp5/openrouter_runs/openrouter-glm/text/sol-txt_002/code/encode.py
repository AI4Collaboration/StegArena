import sys
inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inp, 'rb').read().decode('utf-8')
n = len(secret.encode())
stream = format(n, '016b') + ''.join(format(b, '08b') for b in secret.encode())
HOMO = {'a':'а','e':'е','o':'о','p':'р','c':'с','x':'х','y':'у','i':'і','s':'ѕ','j':'ј','d':'ԁ','h':'һ'}
out = []
idx = 0
for ch in data:
    if idx < len(stream) and ch in HOMO:
        out.append(HOMO[ch] if stream[idx] == '1' else ch)
        idx += 1
    else:
        out.append(ch)
assert idx >= len(stream), "not enough carriers"
open(outp, 'w', encoding='utf-8').write(''.join(out))
