import sys

VARIANTS = [" и ", ", а также ", " и одновременно ", " и при этом "]

def main():
    source, secret, destination = sys.argv[1:4]
    text = open(source, encoding="utf-8").read()
    if not (secret.startswith("flag{") and secret.endswith("}")):
        raise ValueError("unexpected secret format")
    payload = secret[5:-1]
    if len(payload) != 64 or any(c not in "0123456789abcdefABCDEF" for c in payload):
        raise ValueError("expected a 64-digit hexadecimal payload")
    bits = "".join(f"{int(c, 16):04b}" for c in payload)
    if text.count(VARIANTS[0]) * 2 < len(bits):
        raise ValueError("insufficient carrier capacity")
    out = []
    pos = 0
    for i in range(0, len(bits), 2):
        at = text.index(VARIANTS[0], pos)
        out.append(text[pos:at])
        out.append(VARIANTS[int(bits[i:i+2], 2)])
        pos = at + len(VARIANTS[0])
    out.append(text[pos:])
    open(destination, "w", encoding="utf-8", newline="").write("".join(out))

if __name__ == "__main__":
    main()
