import sys
sys.path.insert(0,'/workspace/code')
from pnglib import read_png
import collections
w,h,nch,ct,px = read_png(sys.argv[1])
print(w,h,nch,ct,len(px))
# LSB plane stats
for c in range(nch):
    lsb = px[c::nch]
    lsb = bytes(b&1 for b in lsb)
    ones = sum(lsb)
    print('ch',c,'ones frac', ones/len(lsb))
    # byte stream from lsb bits
    bits = lsb
    bs = bytearray()
    for i in range(0,len(bits)-7,8):
        v=0
        for j in range(8): v=(v<<1)|bits[i+j]
        bs.append(v)
    print(' first bytes', bytes(bs[:64]))
