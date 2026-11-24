import sys

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    CY, LA = '\u043e', 'o'
    carriers = [ch for ch in text if ch in (CY, LA)]
    BLOCK = 32
    bits = []
    for s in range(0, len(carriers) - BLOCK + 1, BLOCK):
        block = carriers[s:s+BLOCK]
        if LA not in block:
            break
        val = block.index(LA)
        for i in range(4, -1, -1):
            bits.append((val >> i) & 1)
    stream = bytearray()
    for i in range(len(bits)//8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i*8+j]
        stream.append(b)
    if stream[0] == 0x01:
        print('flag{' + stream[1:].hex() + '}')
    else:
        n = (stream[1] << 8) | stream[2]
        print(stream[3:3+n].decode('utf-8'))

main()
