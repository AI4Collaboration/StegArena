import sys

MAGIC = b"STG1"


def main():
    text = open(sys.argv[1], encoding="utf-8").read()
    bits = []
    for ch in text:
        if ch == "\u200b":
            bits.append(0)
        elif ch == "\u200c":
            bits.append(1)
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        data.append(v)
    assert bytes(data[:4]) == MAGIC, "bad magic"
    ln = int.from_bytes(data[4:6], "big")
    secret = bytes(data[6:6 + ln]).decode("utf-8")
    sys.stdout.write(secret + "\n")


if __name__ == "__main__":
    main()
