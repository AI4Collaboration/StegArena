import sys, os, random, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pngio import read_png, write_png

KEY = 0x5eed1234
CAP = 512  # bytes of capacity
MAGIC = b'STG'

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret = secret.encode('utf-8')
    assert len(secret) <= CAP - 7
    w,h,ct,ch,px,plte,trns,filters = read_png(inp)
    px = bytearray(px)
    payload = MAGIC + len(secret).to_bytes(2,'big') + secret
    payload += hashlib.sha256(secret).digest()[:4]
    payload = payload + b'\x00'*(CAP-len(payload))
    bits = ''.join(f'{b:08b}' for b in payload)
    total = w*h*ch
    rng = random.Random(KEY)
    positions = rng.sample(range(total), len(bits))
    rng2 = random.Random(KEY ^ 0xabcd)
    for pos,b in zip(positions, bits):
        v = px[pos]; l = v & 1
        if b=='1' and l==0:
            px[pos] = v+1 if v < 255 else v-1
        elif b=='0' and l==1:
            px[pos] = v-1 if v > 0 else v+1
    write_png(outp,w,h,ct,ch,bytes(px),plte,trns)

main()
