import sys

W = 12  # bits carried per line via trailing whitespace (space=0, tab=1)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, 'r', encoding='utf-8', newline='').read()
    payload = b'STG1' + len(secret.encode('utf-8')).to_bytes(4, 'big') + secret.encode('utf-8')
    bits = ''.join(f'{b:08b}' for b in payload)

    lines = text.split('\n')
    lines = [l.rstrip(' \t\r') for l in lines]

    cap = len(lines) * W
    while cap < len(bits):
        lines.append('')
        cap += W
    bits = bits.ljust(cap, '0')

    out = []
    for i, l in enumerate(lines):
        chunk = bits[i * W:(i + 1) * W]
        ws = ''.join(' ' if c == '0' else '\t' for c in chunk)
        out.append(l + ws)
    open(outp, 'w', encoding='utf-8', newline='').write('\n'.join(out))

if __name__ == '__main__':
    main()
