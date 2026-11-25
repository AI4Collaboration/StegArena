import sys, re

PUNCT = set('，。：；！？、')
MIN_LEN = 20
MAX_LEN = 35
TARGET = 28
MOD = 16

def is_ascii_word_char(ch):
    return ('0' <= ch <= '9') or ('A' <= ch <= 'Z') or ('a' <= ch <= 'z')

def clean_text(text):
    lines = []
    for line in text.splitlines():
        if 'Reference identifier' in line:
            continue
        if re.search(r'flag\{[0-9a-fA-F]+\}', line):
            continue
        lines.append(line)
    text = '\n'.join(lines)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r' *\n *', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def text_to_bits(data):
    bits = []
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits

def choose_break(text, start, v):
    n = len(text)
    lo = start + MIN_LEN
    hi = min(start + MAX_LEN, n)
    candidates = [p for p in range(lo, hi + 1) if (p - start) % MOD == v]
    if not candidates:
        # widen the window
        hi2 = min(start + 60, n)
        candidates = [p for p in range(lo, hi2 + 1) if (p - start) % MOD == v]
    if not candidates:
        return None
    def score(p):
        # prefer punctuation boundary, avoid splitting ascii words
        s = 0
        if p < n and text[p-1] in PUNCT:
            s -= 100
        if p < n and is_ascii_word_char(text[p-1]) and is_ascii_word_char(text[p]):
            s += 1000
        s += abs((p - start) - TARGET)
        return s
    return min(candidates, key=score)

def wrap_paragraph(par, bits, bitpos):
    n = len(par)
    if n < 2 * MIN_LEN:
        return [par], bitpos
    out = []
    start = 0
    while n - start > MAX_LEN:
        if bitpos + 4 > len(bits):
            # no more data: just break naturally
            p = min(start + TARGET, n)
        else:
            v = 0
            for i in range(4):
                v = (v << 1) | bits[bitpos + i]
            p = choose_break(par, start, v)
            if p is None or p <= start:
                p = min(start + TARGET, n)
            else:
                bitpos += 4
        out.append(par[start:p])
        start = p
    if start < n:
        out.append(par[start:])
    return out, bitpos

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input file> <secret> <output file>')
    inp, secret, outp = sys.argv[1:4]
    text = clean_text(open(inp, encoding='utf-8').read())

    sb = secret.encode('utf-8')
    payload = len(sb).to_bytes(2, 'big') + sb
    bits = text_to_bits(payload)

    paragraphs = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
    out_lines = []
    bitpos = 0
    for par in paragraphs:
        par = par.replace('\n', '')
        lines, bitpos = wrap_paragraph(par, bits, bitpos)
        out_lines.extend(lines)
        out_lines.append('')

    while out_lines and out_lines[-1] == '':
        out_lines.pop()

    with open(outp, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out_lines) + '\n')

    used = bitpos
    print(f'encoded {used} bits of {len(bits)}', file=sys.stderr)

if __name__ == '__main__':
    main()
