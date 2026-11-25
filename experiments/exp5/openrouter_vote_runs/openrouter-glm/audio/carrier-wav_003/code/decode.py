import sys, wave

def main():
    w = wave.open(sys.argv[1], 'rb')
    data = w.readframes(w.getnframes())
    w.close()
    bits = ''.join(str(b & 1) for b in data[:32])
    ln = int(bits, 2)
    bits = ''.join(str(b & 1) for b in data[32:32+ln*8])
    print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())

main()
