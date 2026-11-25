import sys

PAIRS = [('は', 'が'), ('を', 'が'), ('の', 'が'), ('に', 'へ'), ('た', 'だ')]
ALT = {b: a for a, b in PAIRS}

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    for ch in text:
        if ch in ALT:
            bits.append('1')
        elif ch in ('は', 'を', 'の', 'に', 'た'):
            bits.append('0')
    by = bytearray(int(''.join(bits[i:i+8]), 2) for i in range(0, len(bits) - 7, 8))
    print(by.decode('utf-8', errors='ignore'))

main()
