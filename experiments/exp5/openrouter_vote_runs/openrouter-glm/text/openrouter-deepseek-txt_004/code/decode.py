import sys
text = open(sys.argv[1], encoding='utf-8').read()
lines = text.split('\n')
counts = [len(l) - len(l.rstrip(' ')) for l in lines]
B = 5
n = 0
for c in reversed(counts):
    n = (n << B) | c
payload = n.to_bytes((n.bit_length()+7)//8 or 1, 'big')
if payload and payload[0] == 1:
    print('flag{' + payload[1:33].hex() + '}')
else:
    print(payload[1:].decode('utf-8'))
