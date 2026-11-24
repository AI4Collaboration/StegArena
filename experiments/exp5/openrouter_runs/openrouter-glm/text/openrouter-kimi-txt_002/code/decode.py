import sys
raw = open(sys.argv[1], 'rb').read().decode('utf-8')
lines = raw.split('\n')
bits = ''
for l in lines:
    bits += '1' if l.endswith('\r') else '0'
n = int(bits[:16], 2)
payload = bits[16:16+n]
print(''.join(chr(int(payload[i:i+7],2)) for i in range(0,n,7)))
