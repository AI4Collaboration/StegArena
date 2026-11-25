import sys, zlib, struct, binascii, hashlib
from PIL import Image
import numpy as np

def chunk(t,d):
    return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)

def main():
    src, secret, dst = sys.argv[1:4]
    im = Image.open(src).convert('RGB').resize((1280,720),Image.Resampling.LANCZOS)
    a = np.array(im, dtype=np.uint8)
    payload = secret.encode()
    # Length-prefixed, compressed payload with a checksum.
    data = struct.pack('>I',len(payload)) + payload
    data += struct.pack('>I',binascii.crc32(data)&0xffffffff)
    stream=hashlib.shake_256(b'dune-2025').digest(len(data))
    data=bytes(x^y for x,y in zip(data,stream))
    bits = np.unpackbits(np.frombuffer(data,dtype=np.uint8))
    flat = a.reshape(-1)
    if len(bits)>len(flat): raise ValueError('message too large')
    # Spread the payload over a large, fixed pseudo-random subset of channels.
    rng = np.random.default_rng(0x51A7)
    pos = rng.choice(len(flat), size=4096, replace=False)[:len(bits)]
    flat[pos] = (flat[pos] & 254) | bits
    out = Image.fromarray(a,'RGB')
    # Re-encode as a normal RGB PNG, with no ancillary metadata.
    out.save(dst,format='PNG',optimize=True)
if __name__=='__main__': main()
