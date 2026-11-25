import sys
sys.path.insert(0, "/workspace/code")
from steg import decode

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    print(decode(sys.argv[1]))
