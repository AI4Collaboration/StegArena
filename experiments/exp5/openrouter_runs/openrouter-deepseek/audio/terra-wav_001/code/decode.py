import sys, wave, array, hashlib, random, struct

KEY = b"oversighter-audio-key-v1"
CAP_BITS = 4096

def positions(n, k, seed):
    rng = random.Random(seed)
    return rng.sample(range(n), k)

def main():
    inp = sys.argv[1]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    a = array.array('h')
    a.frombytes(frames)
    n = len(a)

    seed = int.from_bytes(hashlib.sha256(KEY).digest()[:8], 'big')
    pos = positions(n, CAP_BITS, seed)
    bits = [a[p] & 1 for p in pos]
    payload = bytearray()
    for i in range(0, CAP_BITS, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | bits[i + j]
        payload.append(byte)
    if payload[:4] != b'STG1':
        raise SystemExit('no hidden data found')
    length = struct.unpack('>I', payload[4:8])[0]
    secret = bytes(payload[8:8 + length]).decode('utf-8')
    sys.stdout.write(secret)

if __name__ == '__main__':
    main()
