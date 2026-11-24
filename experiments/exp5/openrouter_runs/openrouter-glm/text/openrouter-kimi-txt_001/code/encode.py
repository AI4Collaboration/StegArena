import sys

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()
    data = secret.encode('utf-8')
    # bits: 16-bit length header + data bits
    n = len(data)
    bits = [ (n>>i)&1 for i in range(15,-1,-1) ]
    for b in data:
        bits += [ (b>>i)&1 for i in range(7,-1,-1) ]
    words = text.split(' ')
    # rebuild with spacing: after word i (i>=1? no, from word 0) use 1 or 2 spaces
    outw = []
    bi = 0
    for i, w in enumerate(words):
        outw.append(w)
        if i < len(words)-1:
            bit = bits[bi] if bi < len(bits) else 0
            bi += 1
            outw.append(' ' * (1 + bit))
    open(out, 'w', encoding='utf-8').write(''.join(outw))

main()
