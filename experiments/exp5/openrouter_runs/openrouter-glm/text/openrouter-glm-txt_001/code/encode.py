import sys, base64, re, random
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
text = re.sub(r'-----BEGIN PGP SIGNATURE-----.*?-----END PGP SIGNATURE-----\s*', '', text, flags=re.S)
text = text.rstrip('\n') + '\n'
data = base64.b64encode(secret.encode()).decode()
bits = ''.join(format(ord(c),'08b') for c in data)
positions = [i for i,c in enumerate(text) if c==' ' and i+1<len(text) and text[i+1].islower()]
random.seed(1337)
random.shuffle(positions)
chosen = set(positions[:len(bits)])
res = []
for i,c in enumerate(text):
    if i in chosen:
        res.append('\u00a0')
    else:
        res.append(c)
open(out,'w',encoding='utf-8').write(''.join(res))
