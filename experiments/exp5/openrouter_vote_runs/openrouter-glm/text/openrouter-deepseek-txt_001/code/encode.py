import sys, base64, zlib
src, secret, outfile = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(src, encoding='utf-8').read()
payload = base64.b64encode(zlib.compress(secret.encode(), 9)).decode()
stream = chr(len(payload)//100+32) + chr(len(payload)%100+32) + payload
bits = ''.join(format(ord(c)-32, '06b') for c in stream)
words = text.split(' ')
assert len(words)-1 >= len(bits), (len(words)-1, len(bits))
outw = []
for i, w in enumerate(words):
    outw.append(w)
    if i < len(bits) and bits[i] == '1':
        outw.append('')
with open(outfile, 'w', encoding='utf-8') as f:
    f.write(' '.join(outw))
