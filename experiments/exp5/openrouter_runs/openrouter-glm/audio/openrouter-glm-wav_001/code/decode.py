import sys, wave, struct

def main():
    w = wave.open(sys.argv[1], 'rb')
    data = w.readframes(w.getnframes())
    w.close()
    n = len(data)//2
    for step in range(1, n):
        if step * 32 >= n:
            break
        bits = ''.join(str(data[(i*step)*2] & 1) for i in range(32))
        if int(bits, 2).to_bytes(4, 'big') != b'STEG':
            continue
        lb = ''.join(str(data[(32+i)*step*2] & 1) for i in range(32))
        ln = struct.unpack('>I', int(lb, 2).to_bytes(4, 'big'))[0]
        if ln == 0 or ln > 4096 or 64 + ln*8*step > n:
            continue
        nb = ''.join(str(data[(64+i)*step*2] & 1) for i in range(ln*8))
        payload = int(nb, 2).to_bytes(ln, 'big')
        try:
            print(payload.decode())
        except UnicodeDecodeError:
            continue
        return
    raise SystemExit('no message found')

main()
