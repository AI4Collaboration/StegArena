import sys, struct

MAGIC = b'STEG'
BITS_PER_LINE = 2
MOD = 1 << BITS_PER_LINE

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], 'r', encoding='utf-8', newline='') as f:
        data = f.read()
    lines = data.splitlines()
    bits = []
    for line in lines:
        if line.strip() == '':
            continue
        v = len(line) % MOD
        for t in range(BITS_PER_LINE - 1, -1, -1):
            bits.append((v >> t) & 1)
    # search for magic at any bit offset
    n = len(bits)
    for off in range(0, n - 7):
        # check magic
        ok = True
        for i in range(4):
            if off + i*8 + 8 > n:
                ok = False
                break
            byte = 0
            for j in range(8):
                byte = (byte << 1) | bits[off + i*8 + j]
            if byte != MAGIC[i]:
                ok = False
                break
        if not ok:
            continue
        # read length
        if off + 64 > n:
            continue
        length = 0
        for i in range(4, 8):
            byte = 0
            for j in range(8):
                byte = (byte << 1) | bits[off + i*8 + j]
            length = (length << 8) | byte
        if length <= 0 or length > 10000:
            continue
        start = off + 64
        if start + length*8 > n:
            continue
        out = bytearray()
        for i in range(length):
            byte = 0
            for j in range(8):
                byte = (byte << 1) | bits[start + i*8 + j]
            out.append(byte)
        try:
            s = out.decode('utf-8')
        except UnicodeDecodeError:
            continue
        sys.stdout.write(s + '\n')
        return
    raise SystemExit("magic not found")

if __name__ == '__main__':
    main()
