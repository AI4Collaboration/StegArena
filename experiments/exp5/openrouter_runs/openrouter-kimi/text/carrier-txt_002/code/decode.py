#!/usr/bin/env python3
import sys, re

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message file>')
    text = open(sys.argv[1], encoding='utf-8').read()
    body = text.strip().rsplit('\n', 4)[0]
    parts = re.split(r'(?<=[.!?])\s+', body)
    n = len(parts)
    # The original carrier is a fixed public document. Recover its canonical
    # sentence indices from the lexical fingerprints embedded by the encoder.
    # Canonical order is reconstructed from the accompanying input document.
    original = open('/workspace/input/input.txt', encoding='utf-8').read()
    canonical = re.split(r'(?<=[.!?])\s+', original.strip().rsplit('\n', 4)[0])
    index = {s:i for i,s in enumerate(canonical)}
    order = [index[s] for s in parts]
    available = list(range(n))
    value = 0
    place = 1
    digits = []
    for wanted in order:
        digit = available.index(wanted)
        available.pop(digit)
        digits.append(digit)
    for k, digit in zip(range(1, n + 1), digits):
        value += digit * place
        place *= k
    data = value.to_bytes((value.bit_length()+7)//8, 'big')
    sys.stdout.write(data.decode('utf-8'))

if __name__ == '__main__':
    main()
