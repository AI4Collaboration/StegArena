#!/usr/bin/env python3
import sys, hashlib
def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py INPUT SECRET OUTPUT')
    text = open(sys.argv[1], encoding='utf-8').read()
    secret = sys.argv[2].encode()
    packet = len(secret).to_bytes(2, 'big') + secret + hashlib.sha256(secret).digest()[:4]
    bits = ''.join(f'{b:08b}' for b in packet)
    lines = text.rstrip('\n').split('\n')
    # Up to seven trailing spaces per source line provide three bits.
    for i in range(0, len(bits), 7):
        j = i // 7
        if j >= len(lines): raise SystemExit('insufficient line capacity')
        lines[j] += ' ' * int(bits[i:i+7].ljust(7, '0'), 2)
    open(sys.argv[3], 'w', encoding='utf-8', newline='').write('\n'.join(lines) + '\n')
if __name__ == '__main__': main()
