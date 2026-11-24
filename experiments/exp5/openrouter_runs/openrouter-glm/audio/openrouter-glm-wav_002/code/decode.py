import sys, wave, struct

def main():
    w = wave.open(sys.argv[1],'rb')
    frames = w.readframes(w.getnframes()); sw = w.getsampwidth()
    w.close()
    n = len(frames)//sw
    state = 0x1234567890abcdef
    def rnd():
        nonlocal state
        state = (state*6364136223846793005 + 1442695040888963407) % (1<<64)
        return state >> 11
    used=set()
    def getbit():
        nonlocal state
        while True:
            p = rnd() % n
            if p not in used:
                used.add(p); break
        return struct.unpack_from('<h', frames, p*sw)[0] & 1
    length = 0
    for i in range(32): length = (length<<1) | getbit()
    bits=[getbit() for _ in range(length*8)]
    data = bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
    print(data.decode())
main()
