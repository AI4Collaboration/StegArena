import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steg_common import *

def main():
    params, data = read_wav(sys.argv[1])
    n = len(data)
    # read enough bits for magic+length
    pos, _ = positions(n, 64)
    bits = [data[p] & 1 for p in pos]
    header = bits_to_bytes(bits)
    if header[:4] != b'STG1':
        raise SystemExit('no marker')
    length = int.from_bytes(header[4:8], 'big')
    total = 64 + length * 8
    pos, _ = positions(n, total)
    bits = [data[p] & 1 for p in pos]
    secret = bits_to_bytes(bits[64:]).decode('utf-8')
    sys.stdout.write(secret)

if __name__ == '__main__':
    main()
