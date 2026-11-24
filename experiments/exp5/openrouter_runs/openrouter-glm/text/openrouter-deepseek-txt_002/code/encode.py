import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data) + '00000000'
positions = [i for i,ch in enumerate(text) if ch == ' ']
assert len(positions) >= len(bits), (len(positions), len(bits))
out_chars = list(text)
for i, pos in enumerate(positions[:len(bits)]):
    out_chars[pos] = '\u200b' if bits[i]=='0' else '\u200c'
open(out,'w',encoding='utf-8').write(''.join(out_chars))
