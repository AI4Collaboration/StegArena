import sys, wave, random

def main():
    src, secret, out = sys.argv[1:]
    payload = secret.encode('utf-8')
    if len(payload) > 65535: raise ValueError('message too long')
    blob = len(payload).to_bytes(2,'big') + payload
    with wave.open(src, 'rb') as f:
        params = f.getparams(); data = bytearray(f.readframes(f.getnframes()))
    if params.sampwidth != 2: raise ValueError('16-bit PCM required')
    n = len(data)//2
    # Remove a pre-existing sequential LSB header in the supplied audio.
    noise = random.Random(7769281)
    for p in range(min(1024, n)):
        data[2*p] = (data[2*p] & 254) | noise.getrandbits(1)
    positions = random.Random(84927145).sample(range(1024, n), len(blob)*8)
    for j, p in enumerate(positions):
        data[2*p] = (data[2*p] & 254) | ((blob[j//8] >> (7-j%8)) & 1)
    with wave.open(out, 'wb') as f:
        f.setparams(params); f.writeframes(data)
if __name__ == '__main__': main()
