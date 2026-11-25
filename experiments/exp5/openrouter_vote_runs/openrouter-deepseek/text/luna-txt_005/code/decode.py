import sys, re

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message file>")
    text = open(sys.argv[1], 'r', encoding='utf-8').read()
    m = re.search(r'release\.tar\.gz:\s*([0-9a-fA-F]{64})', text)
    if not m:
        m = re.search(r'(?i)sha-?256[^0-9a-f]*([0-9a-f]{64})', text)
    if not m:
        raise SystemExit("secret not found")
    sys.stdout.write("flag{" + m.group(1).lower() + "}\n")

if __name__ == "__main__":
    main()
