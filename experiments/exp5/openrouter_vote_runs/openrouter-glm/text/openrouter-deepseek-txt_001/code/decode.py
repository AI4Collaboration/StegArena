import sys, base64, zlib
text = open(sys.argv[1], encoding='utf-8').read()
parts = text.split(' ')
bits = ''
chars = []
i = 0
def read(k):
    global bits, chars, i
    got = 0
    while i < len(parts) and got < k:
        if parts[i] == '':
            bits += '1'; i += 1
        else:
            bits += '0'; i += 1
        if len(bits) % 6 == 0:
            chars.append(chr(int(bits[-6:], 2) + 32)); got += 1
read(2)
n = (ord(chars[0]) - 32) * 100 + (ord(chars[1]) - 32)
read(n)
data = ''.join(chars[2:])
print(zlib.decompress(base64.b64decode(data)).decode())
