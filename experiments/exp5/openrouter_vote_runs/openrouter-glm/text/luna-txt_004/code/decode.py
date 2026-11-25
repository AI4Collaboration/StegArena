import sys, unicodedata, math, re

MAXITEM = 24

def split_sents(text):
    return re.split(r'(?<=[。])', text)

def is_run(s):
    if '、' not in s:
        return False
    items = s.split('、')
    return len(items) >= 2 and all(len(i) <= MAXITEM for i in items)

def rank(items):
    k = len(items)
    order = sorted(items)
    pos = {v: i for i, v in enumerate(order)}
    r = 0
    pool = list(range(k))
    for ch in items:
        p = pos[ch]
        r += p * math.factorial(len(pool) - 1)
        pool.pop(p)
    return r

def main():
    text = unicodedata.normalize('NFC', open(sys.argv[1], encoding='utf-8').read())
    runs = [p.split('、') for p in split_sents(text) if is_run(p)]
    val = 0
    for items in runs:
        val = val * math.factorial(len(items)) + rank(items)
    bits = bin(val)[2:].zfill(256)
    out = bytearray(int(bits[k:k+8], 2) for k in range(0, 256, 8))
    print('flag{' + out.hex() + '}')

main()
