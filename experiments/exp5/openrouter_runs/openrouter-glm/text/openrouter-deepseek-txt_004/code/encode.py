import sys, unicodedata
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
if secret.startswith('flag{') and secret.endswith('}') and len(secret)==71:
    bits = '1' + ''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))
else:
    d = secret.encode('utf-8')
    bits = '0' + f'{len(d):016b}' + ''.join(f'{b:08b}' for b in d)
res=[]; i=0
for ch in text:
    if i < len(bits) and unicodedata.decomposition(ch) and ch not in '：':
        res.append(unicodedata.normalize('NFD', ch) if bits[i]=='1' else ch)
        i+=1
    else:
        res.append(ch)
if i < len(bits): sys.exit('capacity exceeded')
open(out,'w',encoding='utf-8').write(''.join(res))
