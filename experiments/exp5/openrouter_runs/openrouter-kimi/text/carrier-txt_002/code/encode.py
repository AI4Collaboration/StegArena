#!/usr/bin/env python3
import sys, re, math

def sentences(text):
    return re.split(r'(?<=[.!?])\s+', text.strip())

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input file> <secret> <output file>')
    text = open(sys.argv[1], encoding='utf-8').read()
    secret = sys.argv[2].encode('utf-8')
    body, signature = text.strip().rsplit('\n', 4)[0], text.strip().rsplit('\n', 4)[1:]
    parts = sentences(body)
    n = len(parts)
    value = int.from_bytes(secret, 'big')
    if value >= math.factorial(n):
        raise SystemExit('secret too large for carrier')
    # Factorial-base representation selects each successive sentence.
    available = list(range(n))
    order = []
    for k in range(n, 0, -1):
        value, digit = divmod(value, k)
        order.append(available.pop(digit))
    assert value == 0
    reordered = [parts[i] for i in order]
    # Keep the original paragraph sizes so the result remains an ordinary letter.
    counts = [len(sentences(p)) for p in re.split(r'\n\s*\n', body)]
    out, pos = [], 0
    for count in counts:
        out.append(' '.join(reordered[pos:pos+count]))
        pos += count
    with open(sys.argv[3], 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(out) + '\n\n' + '\n'.join(signature) + '\n')

if __name__ == '__main__':
    main()
