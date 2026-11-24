import sys

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    chunks = []
    for ln in text.split('\n'):
        c = ''
        for ch in reversed(ln):
            if ch == ' ': c = '0' + c
            elif ch == '\t': c = '1' + c
            else: break
        chunks.append(c)
    bits = ''.join(chunks)
    n = int(bits[:16],2)
    print(bytes(int(bits[16+i*8:24+i*8],2) for i in range(n)).decode('utf-8'))

main()
