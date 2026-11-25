import sys

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()
    data = secret.encode('utf-8')
    bits = ''.join(format(b, '08b') for b in data)
    # synonm pairs: (preferred, alternative)
    pairs = [('は', 'が'), ('を', 'が'), ('の', 'が'), ('に', 'へ'), ('た', 'だ')]
    # build list of candidate positions: (index, char, bit_char_if_alternative)
    cands = []
    for i, ch in enumerate(text):
        for a, b in pairs:
            if ch == a:
                cands.append((i, b))
                break
    if len(cands) < len(bits):
        sys.exit('not enough capacity')
    res = list(text)
    for (i, alt), bit in zip(cands, bits):
        if bit == '1':
            res[i] = alt
    open(out, 'w', encoding='utf-8', newline='').write(''.join(res))

main()
