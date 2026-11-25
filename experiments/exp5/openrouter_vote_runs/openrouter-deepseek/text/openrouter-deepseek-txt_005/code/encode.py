import sys, struct, re

MAGIC = b'STEG'
BITS_PER_LINE = 2
MOD = 1 << BITS_PER_LINE
TARGET = 62
MINL = 25
MAXL = 100


def text_to_bits(data: bytes):
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def line_cost(L):
    c = abs(L - TARGET)
    if L < MINL:
        c += (MINL - L) * 5
    if L > MAXL:
        c += (L - MAXL) * 5
    return c


def dp_lines(words, bits, bitpos, L):
    """Break words into exactly L lines with parity constraints.
    Returns list of lines or None."""
    m = len(words)
    if L < 1 or L > m:
        return None
    if bitpos + L * BITS_PER_LINE > len(bits):
        return None
    plen = [0] * (m + 1)
    for i in range(1, m + 1):
        plen[i] = plen[i-1] + (len(words[i-1]) if i == 1 else 1 + len(words[i-1]))
    INF = float('inf')
    dp = [[INF] * (m + 1) for _ in range(L + 1)]
    par = [[-1] * (m + 1) for _ in range(L + 1)]
    dp[0][0] = 0
    for j in range(L):
        bp = bitpos + j * BITS_PER_LINE
        val = 0
        for t in range(BITS_PER_LINE):
            val = (val << 1) | bits[bp + t]
        row = dp[j]
        nrow = dp[j+1]
        npar = par[j+1]
        for i in range(m + 1):
            base = row[i]
            if base == INF:
                continue
            off = plen[i] + (1 if i > 0 else 0)
            for k in range(i + 1, m + 1):
                Ln = plen[k] - off
                if Ln > MAXL + 30:
                    break
                if Ln % MOD != val:
                    continue
                c = base + line_cost(Ln)
                if c < nrow[k]:
                    nrow[k] = c
                    npar[k] = i
    if dp[L][m] == INF:
        return None
    idxs = []
    k = m
    for j in range(L, 0, -1):
        i = par[j][k]
        idxs.append((i, k))
        k = i
    idxs.reverse()
    return [' '.join(words[i:k]) for i, k in idxs]


FILLER = ['также', 'необходимо', 'согласовать', 'условия', 'работы', 'участников',
          'сроки', 'сведения', 'порядок', 'ответственных', 'сотрудников', 'при',
          'этом', 'дополнительно', 'актуальной', 'информацией', 'выполнения',
          'обязательств', 'проверки', 'готовности', 'документов', 'материалов']


def encode_paragraph(words, bits, bitpos, target_lines):
    deltas = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 8, -8, 10, -10, 12, -12]
    for delta in deltas:
        L = target_lines + delta
        lines = dp_lines(words, bits, bitpos, L)
        if lines is not None:
            return lines, bitpos + L * BITS_PER_LINE
    # append filler words and retry
    words = list(words)
    for extra in range(1, 40):
        words.append(FILLER[extra % len(FILLER)])
        for delta in deltas:
            L = target_lines + delta
            lines = dp_lines(words, bits, bitpos, L)
            if lines is not None:
                return lines, bitpos + L * BITS_PER_LINE
    return None, bitpos


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, 'r', encoding='utf-8') as f:
        text = f.read()
    secret_bytes = secret.encode('utf-8')
    payload = MAGIC + struct.pack('>I', len(secret_bytes)) + secret_bytes
    bits = text_to_bits(payload)
    while len(bits) % BITS_PER_LINE:
        bits.append(0)
    total_lines_needed = len(bits) // BITS_PER_LINE

    raw_lines = text.split('\n')
    header = []
    idx = 0
    while idx < len(raw_lines) and raw_lines[idx].strip() != '':
        header.append(raw_lines[idx])
        idx += 1
    while idx < len(raw_lines) and raw_lines[idx].strip() == '':
        idx += 1
    body_text = '\n'.join(raw_lines[idx:])
    paragraphs = [p.split() for p in re.split(r'\n\s*\n', body_text) if p.strip()]
    # merge very short paragraphs into the next one
    merged = []
    carry = []
    for p in paragraphs:
        p = carry + p
        carry = []
        if len(p) < 15:
            carry = p
            continue
        merged.append(p)
    if carry:
        if merged:
            merged[-1] = merged[-1] + carry
        else:
            merged.append(carry)
    paragraphs = merged

    out = list(header)
    out.append('')
    bitpos = 0
    remaining_chars = sum(sum(len(w) for w in p) + len(p) - 1 for p in paragraphs)
    for pi, p in enumerate(paragraphs):
        pchars = sum(len(w) for w in p) + len(p) - 1
        remaining_bits = len(bits) - bitpos
        remaining_lines = remaining_bits // BITS_PER_LINE
        if pi == len(paragraphs) - 1:
            tl = remaining_lines
        else:
            tl = max(1, round(remaining_lines * pchars / remaining_chars))
        lines, bitpos = encode_paragraph(p, bits, bitpos, tl)
        if lines is None:
            raise SystemExit("failed to encode paragraph %d" % pi)
        out.extend(lines)
        out.append('')
        remaining_chars -= pchars
    if bitpos < len(bits):
        raise SystemExit("bits remaining: %d" % (len(bits) - bitpos))
    while out and out[-1] == '':
        out.pop()
    with open(outp, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
