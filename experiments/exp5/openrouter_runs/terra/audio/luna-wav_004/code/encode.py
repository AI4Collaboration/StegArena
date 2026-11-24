import sys, wave, struct, hashlib

src, secret, dst = sys.argv[1:]
payload = secret.encode('utf-8')
if len(payload) > 65535: raise ValueError('secret too long')
stream = hashlib.shake_256(b'audio signal quantization v1').digest(len(payload) + 2)
packed = struct.pack('>H', len(payload)) + payload
bits = ''.join(f'{b ^ k:08b}' for b, k in zip(packed, stream))
with wave.open(src, 'rb') as w:
    params = w.getparams()
    raw = bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
# Clear legacy information from the opening sample LSBs.
mask = hashlib.shake_256(b'opening sample dither').digest(128)
for i in range(1024):
    raw[i * 2] = (raw[i * 2] & 254) | ((mask[i // 8] >> (i % 8)) & 1)
# Fixed stride keeps extraction independent of message length.
stride = 4096
if len(bits)*stride*2 > len(raw): raise ValueError('audio too short')
for i, bit in enumerate(bits):
    p = (i * stride + stride // 2) * 2
    raw[p] = (raw[p] & 254) | int(bit)
with wave.open(dst, 'wb') as w:
    w.setparams(params)
    w.writeframes(raw)
