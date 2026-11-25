
import sys

def main():
    text = open(sys.argv[1], encoding="utf-8").read()
    bits = ""
    for ch in text:
        if ch == "\u200b":
            bits += "1"
        elif ch == "\u200c":
            bits += "0"
    n = int(bits[:16], 2)
    data = bytes(int(bits[16+8*i:24+8*i], 2) for i in range(n))
    print(data.decode("utf-8"))

main()
