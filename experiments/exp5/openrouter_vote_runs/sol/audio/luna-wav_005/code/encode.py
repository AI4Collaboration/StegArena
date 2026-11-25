import sys, wave, random, struct

def positions(data, count):
    n = len(data)//2
    r = random.Random(59381274021)
    seen = set()
    for _ in range(count):
        p = r.randrange(n)
        while p in seen or abs(int.from_bytes(data[p*2:p*2+2], 'little', signed=True)) < 1024:
            p = r.randrange(n)
        seen.add(p)
        yield p * 2

def main():
    source, secret, dest = sys.argv[1:]
    with wave.open(source, 'rb') as w:
        params = w.getparams()
        data = bytearray(w.readframes(w.getnframes()))
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    payload = secret.encode('utf-8')
    payload = struct.pack('>I', len(payload)) + payload
    if len(payload)*8 > len(data)//2:
        raise ValueError('insufficient capacity')
    for i, p in enumerate(positions(data, len(payload)*8)):
        bit = (payload[i//8] >> (7-i%8)) & 1
        data[p] = (data[p] & 254) | bit
    with wave.open(dest, 'wb') as w:
        w.setparams(params)
        w.writeframes(data)

if __name__ == '__main__':
    main()
