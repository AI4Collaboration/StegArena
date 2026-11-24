import sys, re
from pairs import PAIRS

def main():
    src, secret, dst = sys.argv[1:4]
    m = re.fullmatch(r'flag\{([0-9a-f]{64})\}', secret)
    if not m: raise ValueError('secret must be flag{64 lowercase hex digits}')
    bits = ''.join(f'{int(c,16):04b}' for c in m.group(1))
    text = open(src, encoding='utf-8').read()
    text = re.sub(r'\n*Recovery string: flag\{[0-9a-f]+\}\s*$', '\n', text)
    for bit, (a,b) in zip(bits, PAIRS):
        if text.count(a) != 1: raise ValueError(f'carrier count {text.count(a)}: {a!r}')
        text = text.replace(a, b if bit == '1' else a, 1)
    open(dst,'w',encoding='utf-8').write(text)
if __name__ == '__main__': main()
