import sys, re

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    # extract spacing between words
    bits = []
    i = 0
    # walk through, find runs of spaces that separate words (not newlines)
    parts = re.split(r'(\s+)', text)
    for seg in parts:
        if seg and set(seg) <= {' '} and len(seg) >= 1:
            bits.append(len(seg) - 1)
    # first 16 bits length
    if len(bits) < 16:
        print(''); return
    n = 0
    for b in bits[:16]:
        n = (n<<1) | b
    data = bytearray()
    bb = bits[16:16+n*8]
    for i in range(0, len(bb), 8):
        chunk = bb[i:i+8]
        if len(chunk) < 8: break
        v = 0
        for b in chunk:
            v = (v<<1) | b
        data.append(v)
    sys.stdout.write(data.decode('utf-8', 'replace') + '\n')

main()
