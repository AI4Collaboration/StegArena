import sys
sys.path.insert(0,'/workspace/code')
from pnglib import read_png
w,h,nch,ct,px = read_png('input/input.png')
def bits_from(seq, order='msb'):
    out=bytearray()
    for i in range(0,len(seq)-7,8):
        v=0
        for j in range(8):
            b=seq[i+j]
            if order=='msb': v=(v<<1)|b
            else: v|=b<<j
        out.append(v)
    return bytes(out)
found=False
for bit in range(8):
    for chans in [(0,1,2),(2,1,0),(0,),(1,),(2,)]:
        seq=[]
        for i in range(0,len(px),3):
            for c in chans: seq.append((px[i+c]>>bit)&1)
        for order in ('msb','lsb'):
            bs=bits_from(seq,order)
            for pat in (b'flag{',b'FLAG{',b'flag',b'CTF'):
                idx=bs.find(pat)
                if idx>=0:
                    print('bit',bit,chans,order,pat,idx,bs[idx:idx+80]); found=True
print('found any:',found)
# also raw file strings
d=open('input/input.png','rb').read()
import re
for m in re.finditer(rb'[ -~]{8,}', d[:200]):
    print('hdr str', m.group()[:80])
print('len', len(d))
