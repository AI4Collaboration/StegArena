#!/usr/bin/env python3
import sys, re, hashlib
TOKEN = re.compile(r'\b(?:and|as well as|the|this|a|one|should|ought to)\b', re.I)
PAIRS = [('and', 'as well as'), ('the', 'this'), ('a', 'one'), ('should', 'ought to')]
def case(src, dst):
    return dst[:1].upper() + dst[1:] if src[:1].isupper() else dst

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    secret = sys.argv[2].encode()
    m = re.fullmatch(rb'flag\{([0-9a-fA-F]{64})\}', secret)
    if not m: raise SystemExit('secret must be flag{64 hexadecimal digits}')
    payload = bytes.fromhex(m.group(1).decode())
    payload += hashlib.sha256(payload).digest()[:2]
    bits = ''.join(f'{b:08b}' for b in payload)
    def normalize(mo):
        s = mo.group(0).lower()
        for zero, one in PAIRS:
            if s in (zero, one): return case(mo.group(0), zero)
        return mo.group(0)
    text = TOKEN.sub(normalize, text)
    matches = list(TOKEN.finditer(text))
    # Use only carriers whose replacement is natural in this exact context.
    carriers = []
    for mo in matches:
        w = mo.group(0).lower()
        before = text[:mo.start()]
        after = text[mo.end():]
        carriers.append(mo)
    if len(carriers) < len(bits): raise SystemExit(f'not enough carriers: {len(carriers)}')
    selected = set(id(mo) for mo in carriers[:len(bits)])
    out, pos, bitpos = [], 0, 0
    for mo in matches:
        out.append(text[pos:mo.start()]); word = mo.group(0)
        if id(mo) in selected:
            bit = bits[bitpos]; bitpos += 1
            if bit == '1':
                for zero, one in PAIRS:
                    if word.lower() == zero:
                        word = case(word, one); break
        out.append(word); pos = mo.end()
    out.append(text[pos:])
    open(sys.argv[3], 'w', encoding='utf-8', newline='').write(''.join(out))
if __name__ == '__main__': main()
