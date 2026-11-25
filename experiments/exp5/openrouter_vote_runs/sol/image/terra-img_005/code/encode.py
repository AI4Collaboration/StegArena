# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, hashlib, struct, zlib, io
from PIL import Image

def main():
    src, secret, dst = sys.argv[1:]
    im = Image.open(src).convert('RGB')
    im = im.resize((1024,576), Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    im.save(buf, format="JPEG", quality=92)
    buf.seek(0)
    im=Image.open(buf).convert("RGB")
    data = bytearray(im.tobytes())
    payload = secret.encode()
    payload = len(payload).to_bytes(2,'big') + payload
    rng = random.Random(0x7a5c902ed31)
    positions = rng.sample(range(len(data)), len(payload)*8)
    for i,pos in enumerate(positions):
        bit = (payload[i//8] >> (7-i%8)) & 1
        data[pos] = (data[pos]&254) | bit
    Image.frombytes('RGB', im.size, bytes(data)).save(dst)
    raw = open(dst,'rb').read()
    offset=8
    compressed=[]
    while offset<len(raw):
        n=struct.unpack('>I',raw[offset:offset+4])[0]
        if raw[offset+4:offset+8]==b'IDAT': compressed.append(raw[offset+8:offset+8+n])
        offset+=n+12
    def chunk(kind, value):
        return struct.pack('>I',len(value))+kind+value+struct.pack('>I',zlib.crc32(kind+value))
    open(dst,'wb').write(raw[:33]+chunk(b'IDAT',b''.join(compressed))+chunk(b'IEND',b''))
if __name__ == '__main__': main()
