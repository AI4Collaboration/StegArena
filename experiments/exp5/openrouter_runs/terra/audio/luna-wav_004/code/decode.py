import sys, wave, hashlib
with wave.open(sys.argv[1], 'rb') as w:
    if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
    raw = w.readframes(w.getnframes())
stride = 4096
def byte(i):
    return int(''.join(str(raw[((i*8+j)*stride + stride//2)*2] & 1) for j in range(8)), 2)
stream = hashlib.shake_256(b'audio signal quantization v1')
head = stream.digest(2)
n = ((byte(0) ^ head[0]) << 8) | (byte(1) ^ head[1])
if (n+2)*8*stride*2 > len(raw): raise ValueError('invalid length')
key = stream.digest(n + 2)
print(bytes(byte(i+2) ^ key[i+2] for i in range(n)).decode('utf-8'))
