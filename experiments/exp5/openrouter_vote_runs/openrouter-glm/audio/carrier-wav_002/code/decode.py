import sys, wave

def pos(i, nsamp):
    return (i * 2654435761 + 12345) % nsamp

def main():
    w = wave.open(sys.argv[1])
    n = w.getnframes()
    data = w.readframes(n)
    w.close()
    nsamp = len(data)//2
    def bit(i):
        off = pos(i, nsamp)*2
        return (data[off] | (data[off+1]<<8)) & 1
    ln = 0
    for i in range(32):
        ln = (ln<<1) | bit(i)
    total = 32 + ln*8
    bits = ''.join(str(bit(i)) for i in range(total))
    b = bytes(int(bits[i:i+8],2) for i in range(0,total,8))
    print(b[4:].decode())

main()
