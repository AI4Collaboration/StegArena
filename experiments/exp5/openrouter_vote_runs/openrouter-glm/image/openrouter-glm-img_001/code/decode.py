import sys, random
from PIL import Image

def main():
    inp = sys.argv[1]
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    px = im.load()
    rnd = random.Random(0xa11ce)
    candidates = rnd.sample(range(w*h), min(w*h, 200000))
    positions = []
    used = set()
    # replicate selection using original? we can't; instead recompute using
    # variance of the stego image (approx). Fallback: brute force scan.
    # Simpler: recompute with same rule; variance may differ slightly due to +-1.
    # To be safe, gather more candidates and decode greedily.
    def bit_at(pos):
        x, y = pos % w, pos // w
        return px[x, y][0] & 1
    # First 32 bits = length. We must reproduce encoder's position list exactly.
    # Encoder used original image; +-1 changes may alter variance threshold outcomes.
    # Instead decode by scanning candidates in same order with same rule applied to
    # the stego image, but allow tolerance: try both var>=30 and var>=25 lists.
    for thresh in (30, 25, 35, 20, 40):
        rnd2 = random.Random(0xa11ce)
        cands = rnd2.sample(range(w*h), min(w*h, 200000))
        pos_list = []
        used = set()
        for pos in cands:
            if len(pos_list) >= 4096: break
            x, y = pos % w, pos // w
            if x < 2 or x >= w-2 or y < 2 or y >= h-2: continue
            vals = [px[x+dx, y+dy][0] for dx in (-2,-1,0,1,2) for dy in (-2,-1,0,1,2)]
            mean = sum(vals)/len(vals)
            var = sum((v-mean)**2 for v in vals)/len(vals)
            if var < thresh: continue
            if any((abs(pos//w - q//w) < 4 and abs(pos%w - q%w) < 4) for q in used): continue
            used.add(pos); pos_list.append(pos)
        lb = ''.join(str(bit_at(p)) for p in pos_list[:32])
        try:
            n = int(lb, 2)
            if not (0 < n < 1000): continue
            bits = lb + ''.join(str(bit_at(p)) for p in pos_list[32:32+8*n])
            data = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
            s = data[4:].decode('utf-8')
            if s.startswith('flag{') and s.endswith('}'):
                print(s); return
        except Exception:
            continue
    raise SystemExit('decode failed')

main()
