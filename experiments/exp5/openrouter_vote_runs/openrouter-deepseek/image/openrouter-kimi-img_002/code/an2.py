import sys
sys.path.insert(0,'/workspace/code')
from pnglib import read_png
import collections, math
w,h,nch,ct,px = read_png('input/input.png')
# per-row LSB ones fraction for channel 0
for c in range(3):
    print('channel',c)
    for y in range(0,h,60):
        row = px[(y*w)*3+c:(y*w+w)*3:3]
        print(y, round(sum(b&1 for b in row)/w,3), end='  ')
    print()
# check bit planes entropy
for c in range(3):
    for bit in range(8):
        vals = [(b>>bit)&1 for b in px[c::3]]
        p = sum(vals)/len(vals)
        print(c,bit,round(p,4))
