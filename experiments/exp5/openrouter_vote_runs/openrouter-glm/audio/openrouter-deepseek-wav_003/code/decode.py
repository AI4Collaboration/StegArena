import sys, wave

def main(f):
    w = wave.open(f, 'rb')
    n = w.getnframes()
    frames = w.readframes(n)
    w.close()
    total = len(frames)//2
    s = 0x5eed1234
    positions = []
    used = set()
    while len(positions) < 8*256:
        s = (1103515245*s + 12345) & 0x7fffffff
        p = s % total
        if p not in used:
            used.add(p)
            positions.append(p)
    bits = [frames[p*2] & 1 for p in positions]
    ln = 0
    for b in bits[:8]: ln = (ln<<1)|b
    payload = bytes(int(''.join(map(str,bits[8+i*8:16+i*8])),2) for i in range(ln))
    print(payload.decode('utf-8'))

main(sys.argv[1])
