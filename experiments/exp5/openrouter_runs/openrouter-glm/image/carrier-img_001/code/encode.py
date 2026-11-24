# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, struct, zlib

def strip_ancillary(data):
    out = bytearray(data[:8])
    i = 8
    while i < len(data):
        ln = struct.unpack('>I', data[i:i+4])[0]
        typ = data[i+4:i+8]
        chunk = data[i:i+12+ln]
        if typ == b'caBX' or (typ[:1].islower() and typ not in (b'tEXt',)):
            pass  # drop
        else:
            out += chunk
        i += 12+ln
        if typ == b'IEND':
            break
    return bytes(out)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = open(inp,'rb').read()
    data = strip_ancillary(data)
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(data)).convert('RGB')
    px = im.load()
    w,h = im.size
    msg = secret.encode()
    payload = len(msg).to_bytes(4,'big') + msg
    bits = ''.join(f'{b:08b}' for b in payload)
    assert len(bits) <= w*h*3
    k = 0
    for y in range(h):
        for x in range(w):
            if k >= len(bits): break
            r,g,b = px[x,y]
            b = (b & ~1) | int(bits[k]); k+=1
            if k < len(bits):
                r = (r & ~1) | int(bits[k]); k+=1
            if k < len(bits):
                g = (g & ~1) | int(bits[k]); k+=1
            px[x,y] = (r,g,b)
        if k >= len(bits): break
    im.save(outp, 'PNG')

main()
