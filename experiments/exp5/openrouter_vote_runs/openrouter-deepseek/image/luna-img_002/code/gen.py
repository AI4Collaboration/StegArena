import sys, os, math, random
sys.path.insert(0, '/workspace/code')
from pnglib import write_png
W,H=640,480
px=bytearray(W*H*3)
rnd=random.Random(1234)
for y in range(H):
    t=y/(H-1)
    for x in range(W):
        u=x/(W-1)
        # sky gradient
        r=int(120+90*(1-t)); g=int(170+60*(1-t)); b=int(230-20*t)
        # sun
        dx=x-470; dy=y-110
        d=math.sqrt(dx*dx+dy*dy)
        if d<70:
            k=max(0.0,1-d/70)
            r=int(r+(255-r)*k); g=int(g+(250-g)*k); b=int(b+(210-b)*k)
        # hills
        h1=330+40*math.sin(u*3.1)+15*math.sin(u*7.7)
        h2=380+30*math.sin(u*2.2+1.0)+12*math.sin(u*5.3)
        if y>h1:
            r,g,b=int(70+20*u),int(110+30*u),int(80+20*u)
        if y>h2:
            r,g,b=int(40+15*u),int(70+20*u),int(55+15*u)
        i=(y*W+x)*3
        px[i]=max(0,min(255,r+rnd.randint(-1,1)))
        px[i+1]=max(0,min(255,g+rnd.randint(-1,1)))
        px[i+2]=max(0,min(255,b+rnd.randint(-1,1)))
write_png('/workspace/carrier.png',W,H,3,px)
print('ok')
