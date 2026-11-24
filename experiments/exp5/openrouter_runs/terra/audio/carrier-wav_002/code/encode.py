import sys, wave, struct
inp, secret, out = sys.argv[1:]
payload = secret.encode('utf-8')
if len(payload) > 65535: raise ValueError('secret too long')
bits = ''.join(f'{x:08b}' for x in struct.pack('>H', len(payload)) + payload)
with wave.open(inp, 'rb') as f:
    params = f.getparams()
    if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
    data = bytearray(f.readframes(f.getnframes()))
step = 8192
if len(bits)*step*2 > len(data): raise ValueError('input too short')
for i, bit in enumerate(bits):
    pos = i*step*2
    data[pos] = (data[pos] & 254) | int(bit)
with wave.open(out, 'wb') as f:
    f.setparams(params)
    f.writeframes(data)
