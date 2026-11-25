import sys, unicodedata, math, re

MAXITEM = 24

def split_sents(text):
    # split keeping delimiters
    parts = re.split(r'(?<=[。])', text)
    return parts

def is_run(s):
    if '、' not in s:
        return False
    items = s.split('、')
    return len(items) >= 2 and all(len(i) <= MAXITEM for i in items)

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = unicodedata.normalize('NFC', open(inp, encoding='utf-8').read())
    lines = [l for l in text.split('\n') if not l.strip().startswith('flag{')]
    text = '\n'.join(lines)
    m = re.fullmatch(r'flag\{([0-9a-f]{64})\}', secret)
    data = bytes.fromhex(m.group(1)) if m else secret.encode('utf-8')
    bits = ''.join(f'{b:08b}' for b in data)
    parts = split_sents(text)
    runs = [p.split('、') for p in parts if is_run(p)]
    cap = sum(math.floor(math.log2(math.factorial(len(r)))) for r in runs)
    if cap < len(bits):
        sys.stderr.write(f'insufficient capacity {cap} < {len(bits)}\n')
        sys.exit(1)
    val = int(bits, 2)
    new_runs = []
    for items in runs:
        k = len(items)
        f = math.factorial(k)
        r = val % f
        val //= f
        pool = sorted(range(k), key=lambda i: items[i])
        perm = []
        for pos in range(k):
            f2 = math.factorial(k - 1 - pos)
            idx = r // f2
            r %= f2
            perm.append(pool.pop(idx))
        new_runs.append([items[i] for i in perm])
    it = iter(new_runs)
    res = []
    for p in parts:
        if is_run(p):
            res.append('、'.join(next(it)))
        else:
            res.append(p)
    open(out, 'w', encoding='utf-8').write(''.join(res))

main()
