import sys, math
sys.path.insert(0, '/workspace/code')
from pnglib import write_png

W, H = 900, 600
px = bytearray(W*H*3)

def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x-e0)/(e1-e0)))
    return t*t*(3-2*t)

for y in range(H):
    t = y/(H-1)
    for x in range(W):
        u = x/(W-1)
        # sky: soft blue to pale
        r = 150 + 80*(1-t)
        g = 190 + 50*(1-t)
        b = 235 - 10*t
        # soft sun glow
        dx = (x-700)/1.0; dy = (y-140)/1.0
        d = math.sqrt(dx*dx+dy*dy)
        k = max(0.0, 1.0 - d/260.0)
        k = k*k
        r += (255-r)*k*0.9; g += (250-g)*k*0.9; b += (225-b)*k*0.9
        # soft clouds (smooth blobs)
        for (cx, cy, rx, ry, amp) in [(220,120,180,50,0.55),(430,80,150,40,0.45),(600,190,200,45,0.35),(120,200,140,35,0.3)]:
            dd = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
            if dd < 1.0:
                kk = (1.0-dd)**2 * amp
                r += (255-r)*kk; g += (255-g)*kk; b += (255-b)*kk
        # water below horizon
        hz = 380
        if y > hz:
            wt = (y-hz)/(H-hz)
            r = 90 + 40*(1-wt); g = 140 + 40*(1-wt); b = 185 + 30*(1-wt)
            # reflection of sun
            dx = (x-700)/1.0
            dd = (dx*dx)/(120*120) + ((y-hz-60)**2)/(200*200)
            if dd < 1.0:
                kk = (1.0-dd)*0.5
                r += (255-r)*kk; g += (250-g)*kk; b += (230-b)*kk
        # soft hills at horizon
        h1 = hz - 30 - 25*math.sin(u*4.0) - 10*math.sin(u*9.0)
        if y > h1 and y <= hz:
            kk = smoothstep(h1, h1+18, y)
            r = r*(1-kk) + 95*kk; g = g*(1-kk) + 130*kk; b = b*(1-kk) + 120*kk
        i = (y*W+x)*3
        px[i] = max(0, min(255, int(r)))
        px[i+1] = max(0, min(255, int(g)))
        px[i+2] = max(0, min(255, int(b)))

write_png('/workspace/carrier2.png', W, H, 3, px)
print('ok')
