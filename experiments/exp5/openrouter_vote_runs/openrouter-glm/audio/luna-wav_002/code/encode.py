import sys, wave

inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
w = wave.open(inp); params = w.getparams(); sw = w.getsampwidth()
data = bytearray(w.readframes(w.getnframes())); w.close()
payload = len(secret).to_bytes(2,'big') + secret
total = len(data)//sw
stride = total // 4096
bits = ''.join(format(b,'08b') for b in payload)
for i, bit in enumerate(bits):
    p = i*stride*sw
    data[p] = (data[p] & 0xFE) | int(bit)
o = wave.open(out,'wb'); o.setparams(params); o.writeframes(bytes(data)); o.close()
