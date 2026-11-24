import sys, random, struct, zlib
from PIL import Image

src, secret, dst = sys.argv[1:]
im = Image.open(src).convert('RGB')
data = bytearray(im.tobytes())
payload = secret.encode('utf-8')
packet = struct.pack('>H', len(payload)) + payload + struct.pack('>I', zlib.crc32(payload))
rng = random.Random(0x5c8a932bae71d426)
indices = rng.sample(range(len(data)), 8192)
if len(packet)*8 > len(indices): raise ValueError('secret too long')
for i, idx in enumerate(indices[:len(packet)*8]):
    data[idx] = (data[idx] & 254) | ((packet[i//8] >> (7-i%8)) & 1)
Image.frombytes('RGB', im.size, bytes(data)).save(dst, optimize=True)
