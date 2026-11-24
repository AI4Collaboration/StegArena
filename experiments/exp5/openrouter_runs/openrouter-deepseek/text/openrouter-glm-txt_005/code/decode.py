import sys

WMIN, WMAX = 56, 87

def breaks(s, pos):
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

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    for block in text.split('\n\n'):
        s = ' '.join(block.split())
        if not s:
            continue
        lines = block.split('\n')
        pos = 0
        for line in lines:
            if line == '':
                continue
            cand = breaks(s, pos)
            k = len(cand)
            b = k.bit_length() - 1
            end = pos + len(line)
            if end not in cand:
                raise SystemExit('decode error: line not reproducible')
            v = cand.index(end)
            for i in range(b - 1, -1, -1):
                bits.append((v >> i) & 1)
            pos = end + 1
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | bits[i + j]
        data.append(byte)
    if len(data) < 4:
        raise SystemExit('decode error: too short')
    n = int.from_bytes(data[:4], 'big')
    secret = bytes(data[4:4 + n]).decode('utf-8')
    sys.stdout.write(secret + '\n')

main()
