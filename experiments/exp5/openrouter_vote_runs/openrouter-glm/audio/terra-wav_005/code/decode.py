import sys, wave, hashlib

START = 1_000_000
STRIDE = 5000

def main():
    w = wave.open(sys.argv[1]); f = w.readframes(w.getnframes()); w.close()
    n = len(f)//2
    def val(i): return f[2*i] | (f[2*i+1]<<8)
    # read header to find length
    def bit_at(k):
        i = START
        got = 0
        while got <= k:
            v = val(i); sv = v-65536 if v>32767 else v
            if abs(sv) > 500:
                if got == k: return v & 1
                got += 1; i += STRIDE
            else:
                i += 1
        raise AssertionError
    def byte(i):
        return sum(bit_at(i*8+j)<<j for j in range(8))
    magic = bytes(byte(i) for i in range(4))
    assert magic == b'STG1', magic
    ln = int.from_bytes(bytes(byte(i) for i in range(4,8)),'big')
    data = bytes(byte(i) for i in range(8,8+ln))
    h = bytes(byte(i) for i in range(8+ln,8+ln+32))
    assert hashlib.sha256(data).digest() == h
    print(data.decode())
main()
