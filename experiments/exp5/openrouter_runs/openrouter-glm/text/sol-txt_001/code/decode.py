import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
parts = re.split(r'(?<=[.!?])\s+', text)
bits = ''.join('1' if p.endswith(' ') else '0' for p in parts)
bits = bits.rstrip('0')
# trim to multiple of 8
bits = bits[:len(bits)//8*8]
data = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
print(data.decode('utf-8', errors='ignore'))
