import sys
sys.path.insert(0,'/workspace/code')
from pnglib import read_png
w,h,nch,ct,px = read_png('input/input.png')
N=len(px)
# chi-square PoV test on pairs (2k,2k+1) per channel, skipping first 600 samples
import collections
for c in range(3):
    data = px[c::3]
    data = data[200:]  # skip flag region
    cnt = collections.Counter(data)
    chi=0.0; df=0
    for k in range(0,256,2):
        n0=cnt.get(k,0); n1=cnt.get(k+1,0)
        e=(n0+n1)/2
        if e>0:
            chi += (n0-e)**2/e + (n1-e)**2/e
            df+=1
    print('ch',c,'chi',round(chi,1),'df',df)
# also check bit1 plane structure
for c in range(3):
    for bit in (1,2):
        vals=[(b>>bit)&1 for b in px[c::3]]
        print(c,bit,round(sum(vals)/len(vals),4))
