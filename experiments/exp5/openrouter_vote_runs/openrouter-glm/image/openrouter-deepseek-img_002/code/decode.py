import sys, os, random, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pngio import read_png

KEY = 0x5eed1234
CAP = 512
MAGIC = b'STG'

def main():
    w,h,ct,ch,px,plte,trns,filters = read_png(sys.argv[1])
    total = w*h*ch
    rng = random.Random(KEY)
    positions = rng.sample(range(total), CAP*8)
    bits = ''.join(str(px[p]&1) for p in positions)
    data = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
    assert data[:3]==MAGIC, 'no marker'
    ln = int.from_bytes(data[3:5],'big')
    secret = data[5:5+ln]
    assert hashlib.sha256(secret).digest()[:4] == data[5+ln:9+ln], 'checksum'
    sys.stdout.write(secret.decode('utf-8')+'\n')

main()
