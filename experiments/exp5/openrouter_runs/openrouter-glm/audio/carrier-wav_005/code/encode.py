import sys, wave, random, hashlib

MAXBITS = 4096
RATE = 16000
SECONDS = 20

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    # downmix to mono and downsample
    ch = params.nchannels
    sw = params.sampwidth
    fr = params.framerate
    n = params.nframes
    # take first SECONDS seconds
    use = min(n, fr * SECONDS)
    mono = []
    for i in range(use):
        idx = i * ch * sw
        if sw == 2:
            l = int.from_bytes(frames[idx:idx+2], 'little', signed=True)
            r = int.from_bytes(frames[idx+2:idx+4], 'little', signed=True) if ch == 2 else l
            mono.append((l + r) // 2)
        else:
            mono.append(frames[idx])
    # simple decimation with averaging
    step = fr / RATE
    out_samples = []
    pos = 0.0
    while pos < len(mono):
        a = int(pos)
        b = min(int(pos + step), len(mono))
        seg = mono[a:b]
        out_samples.append(sum(seg) // max(1, len(seg)))
        pos += step
    data = bytearray()
    for s in out_samples:
        data += int(s).to_bytes(2, 'little', signed=True)
    # embed
    payload = secret.encode()
    pl = len(payload).to_bytes(4, 'big') + payload
    bits = []
    for byte in pl:
        for i in range(8):
            bits.append((byte >> i) & 1)
    seed = int(hashlib.sha256(b'stego-key-v1').hexdigest(), 16)
    rng = random.Random(seed)
    positions = rng.sample(range(len(data)), MAXBITS)
    for pos_, bit in zip(positions, bits):
        data[pos_] = (data[pos_] & 0xFE) | bit
    w = wave.open(out, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(bytes(data))
    w.close()

main()
