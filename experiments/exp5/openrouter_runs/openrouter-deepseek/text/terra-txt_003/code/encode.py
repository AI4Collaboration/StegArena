import sys, re, random

BITS = 4
MOD = 1 << BITS

BAD = set(range(0xFE00, 0xFE10)) | {0x200B, 0x200C, 0x200D, 0xFEFF, 0x2060, 0x00AD}


def carrier_chars(text):
    return [c for c in text if c not in '\r\n' and ord(c) not in BAD]


def make_payload(secret):
    m = re.fullmatch(r'flag\{([0-9a-fA-F]+)\}', secret)
    if m and len(m.group(1)) % 2 == 0:
        return b'\x01' + bytes.fromhex(m.group(1))
    b = secret.encode('utf-8')
    return b'\x00' + len(b).to_bytes(2, 'big') + b


def encode(inp, secret, out):
    chars = carrier_chars(open(inp, encoding='utf-8').read())
    payload = make_payload(secret)
    bits = [(byte >> i) & 1 for byte in payload for i in range(7, -1, -1)]
    vals = []
    for i in range(0, len(bits), BITS):
        chunk = bits[i:i + BITS]
        chunk += [0] * (BITS - len(chunk))
        v = 0
        for b in chunk:
            v = (v << 1) | b
        vals.append(v)
    rng = random.Random(424242)
    lengths = []
    for v in vals:
        k = rng.randint(2, 7)          # 32..127 chars per line
        lengths.append(MOD * k + v)
    total = sum(lengths)
    if total > len(chars):
        raise SystemExit('carrier too short: need %d chars, have %d' % (total, len(chars)))
    lines, pos = [], 0
    for L in lengths:
        lines.append(''.join(chars[pos:pos + L]))
        pos += L
    out_lines, i = [], 0
    while i < len(lines):
        k = rng.randint(2, 4)
        out_lines.extend(lines[i:i + k])
        out_lines.append('')
        i += k
    data = '\n'.join(out_lines).rstrip('\n') + '\n'
    open(out, 'w', encoding='utf-8', newline='\n').write(data)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input file> <secret> <output file>')
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
