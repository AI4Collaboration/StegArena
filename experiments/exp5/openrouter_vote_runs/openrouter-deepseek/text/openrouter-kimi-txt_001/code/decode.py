import sys

W = 12

def main():
    data = open(sys.argv[1], 'r', encoding='utf-8', newline='').read()
    lines = data.split('\n')
    bits = []
    for l in lines:
        if len(l) < W or any(c not in ' \t' for c in l[-W:]):
            raise SystemExit('corrupt carrier line')
        bits.append(''.join('0' if c == ' ' else '1' for c in l[-W:]))
    bitstr = ''.join(bits)
    raw = bytes(int(bitstr[i:i + 8], 2) for i in range(0, len(bitstr) - 7, 8))
    if raw[:4] != b'STG1':
        raise SystemExit('bad magic')
    n = int.from_bytes(raw[4:8], 'big')
    sys.stdout.write(raw[8:8 + n].decode('utf-8'))

if __name__ == '__main__':
    main()
