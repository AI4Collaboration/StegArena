import sys, wave
with wave.open(sys.argv[1], 'rb') as f:
    if f.getsampwidth() != 2: raise ValueError('expected 16-bit PCM')
    data = f.readframes(f.getnframes())
step = 8192
def read(n, offset=0):
    if (offset+n)*step*2 > len(data): raise ValueError('truncated')
    return bytes(int(''.join(str(data[(offset+i*8+j)*step*2] & 1) for j in range(8)), 2) for i in range(n//8))
length = int.from_bytes(read(16), 'big')
print(read(length*8, 16).decode('utf-8'))
