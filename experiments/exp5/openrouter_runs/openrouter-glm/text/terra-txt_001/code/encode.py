import sys

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(2,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    lines = text.split('\n')
    per = -(-len(bits)//len(lines))
    idx = 0
    out = []
    for ln in lines:
        chunk = bits[idx:idx+per]; idx += per
        out.append(ln + ''.join(' ' if c=='0' else '\t' for c in chunk))
    if idx < len(bits): raise SystemExit('too many bits')
    open(outp,'w',encoding='utf-8').write('\n'.join(out))

main()
