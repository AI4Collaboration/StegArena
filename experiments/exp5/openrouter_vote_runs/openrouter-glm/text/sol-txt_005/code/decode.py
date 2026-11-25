import sys

PAIRS = [('е','Е'),('о','О'),('а','А'),('р','Р'),('с','С'),('у','У'),('в','В'),('м','М'),('т','Т')]
LO = {lo: hi for lo, hi in PAIRS}
HI = {hi: lo for lo, hi in PAIRS}

def main():
    data = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    for ch in data:
        if ch in HI:
            bits.append(1)
        elif ch in LO:
            bits.append(0)
    n = 0
    for i in range(16):
        n |= bits[i] << i
    payload = bytearray()
    for i in range(n):
        byte = 0
        for j in range(8):
            byte |= bits[16+i*8+j] << j
        payload.append(byte)
    print(payload.decode('utf-8'))

main()
