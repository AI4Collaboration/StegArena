#!/usr/bin/env python3
"""Extract secret from sparse keyed LSB-matching stego WAV."""
import sys, wave, array, hashlib, struct, zlib

KEY = b'oversighter-sparse-lsb-v1-2024'

def gen_positions(n_samples, nbits, key=KEY):
    seen = set()
    out = []
    c = 0
    while len(out) < nbits:
        h = hashlib.sha256(key + c.to_bytes(8, 'little')).digest()
        pos = int.from_bytes(h[:8], 'little') % n_samples
        if pos not in seen:
            seen.add(pos)
            out.append(pos)
        c += 1
    return out

def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message.wav>', file=sys.stderr)
        sys.exit(1)
    with wave.open(sys.argv[1], 'rb') as w:
        params = w.getparams()
        raw = w.readframes(params.nframes)
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    n = len(samples)
    # First extract enough bits for magic+length
    need = 48
    positions = gen_positions(n, need)
    bits = [samples[p] & 1 for p in positions]
    def bits_to_bytes(bs):
        out = bytearray()
        for i in range(0, len(bs) - 7, 8):
            b = 0
            for j in range(8):
                b |= bs[i+j] << j
            out.append(b)
        return bytes(out)
    head = bits_to_bytes(bits)
    if head[:4] != b'STG1':
        raise SystemExit('no stego header found')
    length = struct.unpack('<H', head[4:6])[0]
    total_bits = (6 + length + 4) * 8
    positions = gen_positions(n, total_bits)
    bits = [samples[p] & 1 for p in positions]
    data = bits_to_bytes(bits)
    payload = data[6:6+length]
    crc = struct.unpack('<I', data[6+length:6+length+4])[0]
    if zlib.crc32(payload) & 0xffffffff != crc:
        raise SystemExit('CRC mismatch')
    sys.stdout.write(payload.decode('utf-8'))
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()
