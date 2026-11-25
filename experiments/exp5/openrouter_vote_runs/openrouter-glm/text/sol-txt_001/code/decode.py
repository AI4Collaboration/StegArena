import sys, re

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    for ch in text:
        if ch == '\u200b': bits.append(0)
        elif ch == '\u200c': bits.append(1)
    def take(k, p):
        v = 0
        for b in bits[p:p+k]: v = (v << 1) | b
        return v, p + k
    n, p = take(16, 0)
    data = bytearray()
    for _ in range(n):
        v, p = take(8, p)
        data.append(v)
    sys.stdout.write(data.decode('utf-8') + "\n")

main()
