import sys, zlib, base64
lines = open(sys.argv[1], encoding='utf-8').read().split('\n')
bits = ''
for line in lines:
    s = line[len(line.rstrip(' \t')):]
    if s:
        bits += ''.join('1' if c=='\t' else '0' for c in s)
bits = bits[:len(bits)//2*2]
h = ''.join(f'{int(bits[i],2)<<3 | int(bits[i+1],2):x}' for i in range(0,len(bits),2))
raw = base64.b16decode(h)
d = zlib.decompressobj(-15)
out = d.decompress(raw) + d.flush()
print(out.decode())
