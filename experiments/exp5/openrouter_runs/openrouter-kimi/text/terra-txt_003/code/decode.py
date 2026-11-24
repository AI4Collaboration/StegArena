#!/usr/bin/env python3
import sys

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message file>')
    with open(sys.argv[1], encoding='utf-8') as f:
        lines = f.read().splitlines()
    digits = ''.join(format(len(line) - 24, 'x') for line in lines if 24 <= len(line) <= 39)
    try:
        print(bytes.fromhex(digits).split(b'\x00', 1)[0].decode('utf-8'))
    except (ValueError, UnicodeDecodeError) as e:
        raise SystemExit(f'invalid payload: {e}')

if __name__ == '__main__':
    main()
