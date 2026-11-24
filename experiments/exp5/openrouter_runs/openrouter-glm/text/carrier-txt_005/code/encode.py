import sys, re

def payload_bits(secret):
    data = secret.encode('utf-8')
    m = re.fullmatch(r'flag\{([0-9a-f]+)\}', secret)
    if m and len(m.group(1)) % 2 == 0:
        raw = bytes.fromhex(m.group(1))
        stream = bytes([0x01]) + raw
    else:
        n = len(data)
        stream = bytes([0x00, n >> 8, n & 0xFF]) + data
    bits = []
    for b in stream:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()
    bits = payload_bits(secret)
    BLOCK = 32
    nblocks = -(-len(bits) // 5)
    CY, LA = '\u043e', 'o'
    # collect indices of Cyrillic o carriers
    carriers = [i for i, ch in enumerate(text) if ch == CY]
    if len(carriers) < nblocks * BLOCK:
        raise SystemExit('not enough carriers')
    out = list(text)
    for bi in range(nblocks):
        chunk = bits[bi*5:(bi+1)*5]
        chunk = chunk + [0]*(5-len(chunk))
        val = 0
        for b in chunk:
            val = (val << 1) | b
        out[carriers[bi*BLOCK + val]] = LA
    open(outp, 'w', encoding='utf-8').write(''.join(out))

main()
