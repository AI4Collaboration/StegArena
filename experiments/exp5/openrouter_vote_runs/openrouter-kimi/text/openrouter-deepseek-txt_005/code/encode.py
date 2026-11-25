#!/usr/bin/env python3
import sys, re
# Optional discourse particles.  Each insertion carries one bit.
PARTICLES = ["же", "ведь", "именно", "лишь", "даже", "уже", "все же", "пожалуй"]
def main():
    if len(sys.argv) != 4: raise SystemExit("usage: encode.py INPUT SECRET OUTPUT")
    text = open(sys.argv[1], encoding="utf-8").read()
    raw = sys.argv[2].encode()
    data = len(raw).to_bytes(2, "big") + raw
    bits = ''.join(f'{b:08b}' for b in data)
    # Sentence-initial positions are unobtrusive and independent of word forms.
    spots = [m.end() for m in re.finditer(r'(?<=[А-Яа-яЁё])\s+(?=[А-Яа-яЁё])', text, re.M)]
    if len(bits) > len(spots): raise SystemExit(f"insufficient capacity: {len(bits)} > {len(spots)}")
    for i in range(len(bits)-1, -1, -1):
        if bits[i] == '1':
            p = spots[i]
            text = text[:p] + PARTICLES[i % len(PARTICLES)].capitalize() + ' ' + text[p:]
    open(sys.argv[3], 'w', encoding='utf-8', newline='').write(text)
if __name__ == '__main__': main()
