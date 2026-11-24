import sys, random, struct, zlib
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
data = im.tobytes()
rng = random.Random(0x5c8a932bae71d426)
# random.sample depends on requested sample length, so regenerate after reading length
# use a fixed sample length matching the entire image to allow incremental reading instead
# see encoder's fixed sample size below
indices = rng.sample(range(len(data)), 8192)
def read(n):
    return bytes(sum((data[indices[i*8+j]] & 1) << (7-j) for j in range(8)) for i in range(n))
length = struct.unpack('>H', read(2))[0]
if length > 1018: raise ValueError('invalid payload length')
packet = read(length+6)
payload = packet[2:-4]
if zlib.crc32(payload) != struct.unpack('>I',packet[-4:])[0]: raise ValueError('checksum mismatch')
print(payload.decode('utf-8'))
