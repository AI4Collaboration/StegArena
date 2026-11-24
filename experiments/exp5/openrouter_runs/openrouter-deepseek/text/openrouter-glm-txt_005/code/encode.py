import sys

WMIN, WMAX = 56, 87

def breaks(s, pos):
    """Return list of distinct break positions for widths WMIN..WMAX."""
    n = len(s)
    out = []
    for w in range(WMIN, WMAX + 1):
        if n - pos <= w:
            b = n
        else:
            j = s.rfind(' ', pos, pos + w + 1)
            if j == -1:
                j = s.find(' ', pos + w)
                if j == -1:
                    j = n
            b = j
        if b not in out:
            out.append(b)
    return out

def bits_of(data):
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()
    payload = secret.encode('utf-8')
    stream = len(payload).to_bytes(4, 'big') + payload
    bits = bits_of(stream)
    bi = 0
    blocks = text.split('\n\n')
    out_blocks = []
    for block in blocks:
        s = ' '.join(block.split())
        if not s:
            out_blocks.append('')
            continue
        lines = []
        pos = 0
        while pos < len(s):
            cand = breaks(s, pos)
            k = len(cand)
            b = k.bit_length() - 1  # floor(log2(k))
            v = 0
            for _ in range(b):
                bit = bits[bi] if bi < len(bits) else 0
                bi += 1
                v = (v << 1) | bit
            if v >= k:
                v = k - 1
            br = cand[v]
            lines.append(s[pos:br])
            pos = br + 1
        out_blocks.append('\n'.join(lines))
    result = '\n\n'.join(out_blocks)
    if text.endswith('\n') and not result.endswith('\n'):
        result += '\n'
    open(outp, 'w', encoding='utf-8').write(result)
    if bi < len(bits):
        sys.stderr.write('WARNING: capacity exceeded (%d/%d bits)\n' % (bi, len(bits)))

main()
