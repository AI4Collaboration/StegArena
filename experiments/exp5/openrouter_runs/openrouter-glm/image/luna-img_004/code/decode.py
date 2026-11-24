import sys, zlib, struct

def main():
    data = open(sys.argv[1],'rb').read()
    pos = 8; idat=b''; ihdr=None
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        payload = data[pos+8:pos+8+ln]
        if typ==b'IHDR': ihdr=payload
        if typ==b'IDAT': idat += payload
        pos += 12+ln
    raw = zlib.decompress(idat)
    w = struct.unpack('>I', ihdr[0:4])[0]
    ct = ihdr[9]
    channels = {0:1,2:3,4:2,6:4}[ct]
    stride = w*channels
    h = struct.unpack('>I', ihdr[4:8])[0]
    bits=''
    idx=0
    for row in range(h):
        base = row*(stride+1)+1
        for col in range(stride):
            bits += str(raw[base+col] & 1)
            idx+=1
            if len(bits)>=32:
                n = int(bits[:32],2)
                if len(bits) >= 32 + n*8:
                    msg = int(bits[32:32+n*8],2).to_bytes(n,'big')
                    print(msg.decode())
                    return
    raise SystemExit('not found')

main()
