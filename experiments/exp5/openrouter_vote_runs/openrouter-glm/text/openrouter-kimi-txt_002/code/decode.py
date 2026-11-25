import sys, re

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    m = re.search(r'^\S+\s+([0-9a-f]{64})\s+\(SHA-256\)\s*$', text, re.M)
    if m:
        print('flag{' + m.group(1) + '}')
        return
    # generic fallback: collect all checksum lines
    hs = re.findall(r'^\S+\s+([0-9a-f]+)\s+\(SHA-256\)\s*$', text, re.M)
    if hs:
        data = bytes.fromhex(''.join(hs))
        print(data.decode('utf-8'))
        return
    sys.exit('no data found')

main()
