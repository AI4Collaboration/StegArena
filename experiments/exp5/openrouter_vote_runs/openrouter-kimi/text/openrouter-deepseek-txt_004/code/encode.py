import sys
src, secret, dst = sys.argv[1:]
text = open(src, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data)
out=[]; i=0
for ch in text:
    out.append(ch)
    if (ch in '、。：，．' or ch in '0123456789' or ch in '（）()「」' or ch in 'ー・' or ch == '～' or ch == '％' or ch == '／' or ch == '？' or ch == '！' or ch == '＋' or ch == '＝' or ch == '＆' or ch == '＠' or ch.isascii() and not ch.isspace() and (not out or out[-2] != ' ') or (ch == '\n' and out and out[-2] != '\n')) and i < len(bits):
        if bits[i] == '1': out.append(' ')
        i += 1
if i != len(bits):
    raise SystemExit(f'not enough boundaries: {i}/{len(bits)}')
open(dst,'w',encoding='utf-8',newline='').write(''.join(out))
