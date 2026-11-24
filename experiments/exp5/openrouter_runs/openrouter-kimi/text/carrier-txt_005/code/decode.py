import sys
text = open(sys.argv[1], encoding='utf-8').read()
pairs = {'а':'a', 'е':'e', 'о':'o', 'с':'c', 'р':'p', 'х':'x'}
bits = ''
for ch in text:
    if ch in pairs:
        bits += '0'
    elif ch in pairs.values():
        bits += '1'
data = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)-7, 8))
print(data.split(b'\0', 1)[0].decode('utf-8'))
