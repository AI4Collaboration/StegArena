import sys,re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
text = re.sub(r'\n?flag\{[0-9a-f]+\}\n?', '\n', text)
# hide secret in choice of Japanese equivalent words: use homoglyph pairs
# pairs: (plain, alt) - alt is a rare/variant form
pairs = [('です','です'),]
# simpler: use Unicode variation selectors appended to a common char
bits = ''.join(f'{ord(c):08b}' for c in secret)
# append variation selectors U+FE00/U+FE01 after 'の' occurrences
out_text = []
bi = 0
for ch in text:
    out_text.append(ch)
    if ch == 'の' and bi < len(bits):
        out_text.append('\ufe00' if bits[bi]=='0' else '\ufe01')
        bi += 1
open(out,'w',encoding='utf-8').write(''.join(out_text))
