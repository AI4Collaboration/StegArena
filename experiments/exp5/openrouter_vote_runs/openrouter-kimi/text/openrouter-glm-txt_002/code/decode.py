import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()
bits = ''.join(str(len(line) % 2) for line in lines if line)
data = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits) - 7, 8))
end = data.find(b'}')
if end < 0:
    raise ValueError('no complete message found')
print(data[:end+1].decode('utf-8'))
