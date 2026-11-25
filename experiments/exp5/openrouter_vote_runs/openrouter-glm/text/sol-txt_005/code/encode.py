import sys

PAIRS = [('е','Е'),('о','О'),('а','А'),('р','Р'),('с','С'),('у','У'),('в','В'),('м','М'),('т','Т')]

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = open(inp, encoding='utf-8').read()
    payload = secret.encode('utf-8')
    bits = [(len(payload)>>i)&1 for i in range(16)]
    for b in payload:
        bits.extend((b>>i)&1 for i in range(8))
    # positions of lowercase letters that have a Cyrillic homoglyph
    positions = []
    for idx, ch in enumerate(data):
        for lo, hi in PAIRS:
            if ch == lo:
                positions.append((idx, hi))
                break
    if len(positions) < len(bits):
        raise SystemExit('not enough capacity')
    chars = list(data)
    for bit, (idx, hi) in zip(bits, positions):
        if bit:
            chars[idx] = hi
    open(out, 'w', encoding='utf-8').write(''.join(chars))

main()
