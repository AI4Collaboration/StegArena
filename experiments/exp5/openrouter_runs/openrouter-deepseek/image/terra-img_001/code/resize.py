import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

def resize(src, dst, nw):
    w,h,nch,px = pnglib.read_png(src)
    nh = max(1, round(h*nw/w))
    out = bytearray(nw*nh*nch)
    for y in range(nh):
        y0 = y*h//nh; y1 = max(y0+1, (y+1)*h//nh)
        for x in range(nw):
            x0 = x*w//nw; x1 = max(x0+1, (x+1)*w//nw)
            n = (y1-y0)*(x1-x0)
            for c in range(nch):
                s = 0
                for yy in range(y0,y1):
                    base = yy*w*nch
                    for xx in range(x0,x1):
                        s += px[base+xx*nch+c]
                out[(y*nw+x)*nch+c] = s//n
    pnglib.write_png(dst, nw, nh, nch, out)
    print(dst, nw, nh)

if __name__ == "__main__":
    resize(sys.argv[1], sys.argv[2], int(sys.argv[3]))
