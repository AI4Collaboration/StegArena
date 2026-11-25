import sys, re

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()
    payload = secret.encode('utf-8')
    bits = []
    n = len(payload)
    for i in range(15, -1, -1): bits.append((n >> i) & 1)
    for b in payload:
        for i in range(7, -1, -1): bits.append((b >> i) & 1)
    ZW = {0: '\u200b', 1: '\u200c'}
    # insert one zero-width char after each word, cycling through the bitstream
    outp = []
    bi = 0
    tokens = re.split(r"([A-Za-z']+)", text)
    for tok in tokens:
        outp.append(tok)
        if re.fullmatch(r"[A-Za-z']+", tok) and bi < len(bits):
            outp.append(ZW[bits[bi]])
            bi += 1
    if bi < len(bits):
        sys.stderr.write("not enough words\n"); sys.exit(1)
    open(out, 'w', encoding='utf-8').write(''.join(outp))

main()
