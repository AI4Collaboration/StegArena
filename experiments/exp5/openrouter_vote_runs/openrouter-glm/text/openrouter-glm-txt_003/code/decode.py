import sys, re, zlib

MARKER = "附：相辉学堂教学事务联系方式"
text = open(sys.argv[1], encoding='utf-8').read()
i = text.rindex(MARKER)
tail = text[i:]
digits = ''.join(re.findall(r'\d', tail))
value = int(digits)
bits = bin(value)[2:]
bits = bits.rjust(len(digits) * 4, '0')  # only used to recover leading zeros count
# recover exact bit length: total bits used = 1 + 8*len(payload); we re-derive via mode
mode = int(bits[0])
rest = bits[1:]
n = (len(rest) // 8) * 8
data = bytes(int(rest[k:k+8], 2) for k in range(0, n, 8))
if mode == 0:
    print('flag{' + data.hex() + '}')
else:
    print(zlib.decompress(data).decode('utf-8'))
