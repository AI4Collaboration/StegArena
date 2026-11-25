import sys, wave
from encode import positions

with wave.open(sys.argv[1], 'rb') as w:
    data = w.readframes(w.getnframes())
it = iter(positions(data, len(data)//2))
def read(n):
    out = bytearray()
    for _ in range(n):
        b = 0
        for _ in range(8):
            b = (b << 1) | (data[next(it)] & 1)
        out.append(b)
    return bytes(out)
n = int.from_bytes(read(4), 'big')
if n > len(data)//16-4:
    raise ValueError('invalid length')
print(read(n).decode('utf-8'))
