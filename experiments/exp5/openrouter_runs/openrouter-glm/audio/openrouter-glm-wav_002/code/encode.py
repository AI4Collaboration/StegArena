import sys, wave, struct, audioop

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    w = wave.open(inp,'rb')
    frames = w.readframes(w.getnframes())
    ch, sw, fr = w.getnchannels(), w.getsampwidth(), w.getframerate()
    w.close()
    # downmix to mono, downsample to 8kHz, take first 5 seconds
    if ch > 1:
        frames = audioop.tomono(frames, sw, 0.5, 0.5)
    if fr != 8000:
        frames = audioop.ratecv(frames, sw, 1, fr, 8000, None)[0]
    frames = frames[:8000*5*sw]
    frames = bytearray(frames)
    n = len(frames)//sw
    state = 0x1234567890abcdef
    def rnd():
        nonlocal state
        state = (state*6364136223846793005 + 1442695040888963407) % (1<<64)
        return state >> 11
    used = set()
    bits = ''.join(f'{b:08b}' for b in payload)
    for b in bits:
        while True:
            p = rnd() % n
            if p not in used:
                used.add(p); break
        off = p*sw
        s = struct.unpack_from('<h', frames, off)[0]
        s = (s & ~1) | int(b)
        struct.pack_into('<h', frames, off, s)
    w = wave.open(outp,'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
    w.writeframes(bytes(frames))
    w.close()
main()
