import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding="utf-8").read().replace("\n", " ")
data = secret.encode('utf-8') + b'\x00'
bits = ''.join(f'{b:08b}' for b in data)
# wrap text into lines of ~24 chars
lines = [text[i:i+10485760] for i in range(0, len(text), 10485760)]
out_bytes = bytearray()
for i, ln in enumerate(lines):
    out_bytes += ln.encode('utf-8')
    if i < len(bits):
        out_bytes += b'\r\n' if bits[i] == '1' else b'\n'
    else:
        out_bytes += b'\n'
open(out, 'wb').write(bytes(out_bytes))
