import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steg_common import *

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    params, data = read_wav(inp)
    payload = b'STG1' + len(secret).to_bytes(4, 'big') + secret.encode('utf-8')
    bits = list(bytes_to_bits(payload))
    n = len(data)
    pos, state = positions(n, len(bits))
    for p, bit in zip(pos, bits):
        v = data[p]
        if (v & 1) != bit:
            state = xorshift(state)
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            elif (state >> 63) & 1:
                v += 1
            else:
                v -= 1
            data[p] = v
    write_wav(outp, params, data)

if __name__ == '__main__':
    main()
