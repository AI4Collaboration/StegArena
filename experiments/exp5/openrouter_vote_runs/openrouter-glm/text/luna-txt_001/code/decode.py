import sys
text = open(sys.argv[1], encoding='utf-8').read()
ZW = '\u200b'
bits = []
i = 0
while i < len(text):
    if text[i] == ' ':
        i += 1
        if i < len(text) and text[i] == ZW:
            bits.append(1); i += 1
        else:
            bits.append(0)
    else:
        i += 1
def val(bs):
    v = 0
    for b in bs: v = (v << 1) | b
    return v
n = val(bits[:32])
data = bytearray(val(bits[32+8*k:40+8*k]) for k in range(n))
print(data.decode('utf-8'))
