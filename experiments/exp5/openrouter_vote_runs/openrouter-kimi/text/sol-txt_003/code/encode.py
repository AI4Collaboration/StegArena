import sys
src, secret, dst = sys.argv[1:]
text = open(src, encoding='utf-8').read()
assert secret.startswith('flag{') and secret.endswith('}')
value = secret[5:-1]
assert len(value) == 64 and all(c in '0123456789abcdef' for c in value)
bits = ''.join(f'{int(c,16):04b}' for c in value)
pos = [i for i,c in enumerate(text) if c == '。']
assert len(pos)*2 >= len(bits)
chars = list(text)
variants = '。．.․'
for j,i in enumerate(pos[:128]):
    chars[i] = variants[int(bits[j*2:j*2+2],2)]
open(dst,'w',encoding='utf-8',newline='').write(''.join(chars))
